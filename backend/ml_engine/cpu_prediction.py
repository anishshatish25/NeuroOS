import os
import joblib
import numpy as np
import pandas as pd
from typing import Dict, Any, Optional
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split
from backend.config import settings
from backend.ml_engine.evaluation import ModelEvaluator

MODEL_PATH = os.path.join(settings.ML_MODELS_DIR, "cpu_predictor.joblib")
BASELINE_PATH = os.path.join(settings.ML_MODELS_DIR, "cpu_baseline_linear.joblib")

class CPUPredictor:
    def __init__(self):
        self.model: Optional[RandomForestRegressor] = None
        self.baseline_model: Optional[LinearRegression] = None
        self.metrics: Dict[str, Any] = {}
        self.feature_names = [
            "cpu_percent",
            "cpu_lag_1",
            "cpu_lag_2",
            "cpu_rolling_mean_3",
            "cpu_trend",
            "memory_percent",
            "process_count"
        ]
        self.load_model()

    def load_model(self) -> bool:
        """Loads saved models from disk if present."""
        if os.path.exists(MODEL_PATH):
            try:
                data = joblib.load(MODEL_PATH)
                self.model = data.get("model")
                self.metrics = data.get("metrics", {})
                if os.path.exists(BASELINE_PATH):
                    b_data = joblib.load(BASELINE_PATH)
                    self.baseline_model = b_data.get("model")
                return True
            except Exception as e:
                print(f"Error loading CPU prediction model: {e}")
        return False

    def train(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Trains Random Forest Regressor and baseline Linear Regression on lagged features.
        Target: future CPU usage (next interval).
        """
        if len(df) < 15:
            return {"success": False, "message": "Insufficient data. Need at least 15 historical points."}

        # Build feature matrix
        df_feat = pd.DataFrame()
        df_feat["cpu_percent"] = df["cpu_percent"]
        df_feat["cpu_lag_1"] = df["cpu_percent"].shift(1)
        df_feat["cpu_lag_2"] = df["cpu_percent"].shift(2)
        df_feat["cpu_rolling_mean_3"] = df["cpu_percent"].rolling(3).mean()
        df_feat["cpu_trend"] = df_feat["cpu_percent"] - df_feat["cpu_lag_1"]
        df_feat["memory_percent"] = df["memory_percent"]
        df_feat["process_count"] = df["process_count"]
        df_feat["target_cpu"] = df["cpu_percent"].shift(-1) # next value

        df_feat = df_feat.dropna()
        if len(df_feat) < 10:
            return {"success": False, "message": "Insufficient feature rows after lagging."}

        X = df_feat[self.feature_names]
        y = df_feat["target_cpu"]

        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, shuffle=False)

        # 1. Main model: Random Forest
        rf = RandomForestRegressor(n_estimators=100, max_depth=8, random_state=42)
        rf.fit(X_train, y_train)
        y_pred_rf = rf.predict(X_test)
        rf_metrics = ModelEvaluator.evaluate_regression(y_test.values, y_pred_rf)

        # 2. Baseline model: Linear Regression
        lr = LinearRegression()
        lr.fit(X_train, y_train)
        y_pred_lr = lr.predict(X_test)
        lr_metrics = ModelEvaluator.evaluate_regression(y_test.values, y_pred_lr)

        self.model = rf
        self.baseline_model = lr
        self.metrics = {
            "random_forest": rf_metrics,
            "baseline_linear": lr_metrics,
            "training_samples": len(X_train),
            "test_samples": len(X_test)
        }

        # Save to disk
        os.makedirs(settings.ML_MODELS_DIR, exist_ok=True)
        joblib.dump({"model": rf, "metrics": self.metrics, "features": self.feature_names}, MODEL_PATH)
        joblib.dump({"model": lr, "metrics": lr_metrics}, BASELINE_PATH)

        return {
            "success": True,
            "metrics": self.metrics
        }

    def predict(self, recent_cpus: list, memory_percent: float, process_count: int) -> Dict[str, Any]:
        """Predicts expected CPU usage for the next minute."""
        if self.model is None:
            # Fallback heuristic if model not trained yet
            avg = sum(recent_cpus[-3:]) / len(recent_cpus[-3:]) if recent_cpus else 25.0
            return {
                "predicted_cpu": round(float(avg), 1),
                "is_model_trained": False,
                "model": "heuristic_fallback",
                "confidence": "preliminary"
            }

        curr = recent_cpus[-1] if recent_cpus else 20.0
        lag1 = recent_cpus[-2] if len(recent_cpus) >= 2 else curr
        lag2 = recent_cpus[-3] if len(recent_cpus) >= 3 else lag1
        rolling_3 = (curr + lag1 + lag2) / 3.0
        trend = curr - lag1

        feat_vector = pd.DataFrame([[curr, lag1, lag2, rolling_3, trend, memory_percent, process_count]],
                                   columns=self.feature_names)
        pred = float(self.model.predict(feat_vector)[0])
        pred = max(0.0, min(100.0, pred))

        baseline_pred = None
        if self.baseline_model:
            feat_arr = pd.DataFrame([[curr, lag1, lag2, rolling_3, trend, memory_percent, process_count]],
                                    columns=self.feature_names)
            baseline_pred = float(self.baseline_model.predict(feat_arr)[0])
            baseline_pred = max(0.0, min(100.0, baseline_pred))

        return {
            "predicted_cpu": round(pred, 1),
            "baseline_linear_pred": round(baseline_pred, 1) if baseline_pred is not None else None,
            "is_model_trained": True,
            "model": "RandomForestRegressor",
            "evaluation": self.metrics.get("random_forest", {})
        }

