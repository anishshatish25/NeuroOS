import os
import joblib
import numpy as np
import pandas as pd
from typing import Dict, Any, Optional
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from backend.config import settings
from backend.ml_engine.evaluation import ModelEvaluator

MODEL_PATH = os.path.join(settings.ML_MODELS_DIR, "ram_predictor.joblib")

class MemoryPredictor:
    def __init__(self):
        self.model: Optional[RandomForestRegressor] = None
        self.metrics: Dict[str, Any] = {}
        self.feature_names = [
            "memory_percent",
            "ram_lag_1",
            "ram_lag_2",
            "ram_rolling_mean_3",
            "ram_trend",
            "cpu_percent",
            "process_count"
        ]
        self.load_model()

    def load_model(self) -> bool:
        if os.path.exists(MODEL_PATH):
            try:
                data = joblib.load(MODEL_PATH)
                self.model = data.get("model")
                self.metrics = data.get("metrics", {})
                return True
            except Exception as e:
                print(f"Error loading RAM prediction model: {e}")
        return False

    def train(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Trains Random Forest Regressor to forecast upcoming RAM utilization."""
        if len(df) < 15:
            return {"success": False, "message": "Insufficient data. Need at least 15 historical points."}

        df_feat = pd.DataFrame()
        df_feat["memory_percent"] = df["memory_percent"]
        df_feat["ram_lag_1"] = df["memory_percent"].shift(1)
        df_feat["ram_lag_2"] = df["memory_percent"].shift(2)
        df_feat["ram_rolling_mean_3"] = df["memory_percent"].rolling(3).mean()
        df_feat["ram_trend"] = df_feat["memory_percent"] - df_feat["ram_lag_1"]
        df_feat["cpu_percent"] = df["cpu_percent"]
        df_feat["process_count"] = df["process_count"]
        df_feat["target_ram"] = df["memory_percent"].shift(-1)

        df_feat = df_feat.dropna()
        if len(df_feat) < 10:
            return {"success": False, "message": "Insufficient rows after lagging."}

        X = df_feat[self.feature_names]
        y = df_feat["target_ram"]

        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, shuffle=False)

        rf = RandomForestRegressor(n_estimators=100, max_depth=8, random_state=42)
        rf.fit(X_train, y_train)
        y_pred = rf.predict(X_test)
        rf_metrics = ModelEvaluator.evaluate_regression(y_test.values, y_pred)

        self.model = rf
        self.metrics = {
            "random_forest": rf_metrics,
            "training_samples": len(X_train),
            "test_samples": len(X_test)
        }

        os.makedirs(settings.ML_MODELS_DIR, exist_ok=True)
        joblib.dump({"model": rf, "metrics": self.metrics, "features": self.feature_names}, MODEL_PATH)

        return {"success": True, "metrics": self.metrics}

    def predict(self, recent_rams: list, cpu_percent: float, process_count: int) -> Dict[str, Any]:
        """Predicts expected RAM usage for the next minute."""
        if self.model is None:
            avg = sum(recent_rams[-3:]) / len(recent_rams[-3:]) if recent_rams else 50.0
            return {
                "predicted_ram": round(float(avg), 1),
                "is_model_trained": False,
                "model": "heuristic_fallback",
                "confidence": "preliminary"
            }

        curr = recent_rams[-1] if recent_rams else 50.0
        lag1 = recent_rams[-2] if len(recent_rams) >= 2 else curr
        lag2 = recent_rams[-3] if len(recent_rams) >= 3 else lag1
        rolling_3 = (curr + lag1 + lag2) / 3.0
        trend = curr - lag1

        feat_vector = pd.DataFrame([[curr, lag1, lag2, rolling_3, trend, cpu_percent, process_count]],
                                   columns=self.feature_names)
        pred = float(self.model.predict(feat_vector)[0])
        pred = max(0.0, min(100.0, pred))

        return {
            "predicted_ram": round(pred, 1),
            "is_model_trained": True,
            "model": "RandomForestRegressor",
            "evaluation": self.metrics.get("random_forest", {})
        }

