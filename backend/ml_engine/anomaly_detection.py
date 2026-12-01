import os
import joblib
import numpy as np
import pandas as pd
from typing import Dict, Any, Optional
from sklearn.ensemble import IsolationForest
from backend.config import settings

MODEL_PATH = os.path.join(settings.ML_MODELS_DIR, "anomaly_detector.joblib")

class MLAnomalyDetector:
    def __init__(self):
        self.model: Optional[IsolationForest] = None
        self.metrics: Dict[str, Any] = {}
        self.feature_names = ["cpu_percent", "memory_percent", "disk_percent", "process_count"]
        self.load_model()

    def load_model(self) -> bool:
        if os.path.exists(MODEL_PATH):
            try:
                data = joblib.load(MODEL_PATH)
                self.model = data.get("model")
                self.metrics = data.get("metrics", {})
                return True
            except Exception as e:
                print(f"Error loading Anomaly Detector: {e}")
        return False

    def train(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Trains an Isolation Forest unsupervised model to learn baseline normal behavior."""
        if len(df) < 20:
            return {"success": False, "message": "Need at least 20 historical points for anomaly model."}

        X = df[self.feature_names].dropna()
        iso = IsolationForest(n_estimators=100, contamination=0.05, random_state=42)
        iso.fit(X)

        self.model = iso
        # Anomaly score statistics
        scores = iso.decision_function(X)
        self.metrics = {
            "samples_trained": len(X),
            "contamination_rate": 0.05,
            "mean_normality_score": round(float(np.mean(scores)), 4),
            "min_score": round(float(np.min(scores)), 4)
        }

        os.makedirs(settings.ML_MODELS_DIR, exist_ok=True)
        joblib.dump({"model": iso, "metrics": self.metrics, "features": self.feature_names}, MODEL_PATH)

        return {"success": True, "metrics": self.metrics}

    def detect(self, cpu: float, memory: float, disk: float, processes: int) -> Dict[str, Any]:
        """Evaluates whether current resource signature represents an outlier/anomaly."""
        if self.model is None:
            # Baseline heuristic: if both CPU and RAM are high or extreme
            is_anomaly = (cpu > 90.0 and memory > 85.0) or (cpu > 95.0)
            return {
                "is_anomaly": bool(is_anomaly),
                "anomaly_score": -0.5 if is_anomaly else 0.5,
                "is_model_trained": False,
                "explanation": "Heuristic check: Critical threshold triggered" if is_anomaly else "Normal operational parameters"
            }

        feat_vector = pd.DataFrame([[cpu, memory, disk, processes]],
                                   columns=self.feature_names)
        pred = self.model.predict(feat_vector)[0]
        score = float(self.model.decision_function(feat_vector)[0])
        is_anomaly = bool(pred == -1)

        reasons = []
        if is_anomaly:
            if cpu > 80.0:
                reasons.append("Elevated CPU profile")
            if memory > 80.0:
                reasons.append("Unusual Memory footprint")
            if processes > 250:
                reasons.append("High process density")
            if not reasons:
                reasons.append("Uncommon multi-dimensional resource pattern")

        return {
            "is_anomaly": is_anomaly,
            "anomaly_score": round(score, 4), # negative is anomalous, positive is normal
            "is_model_trained": True,
            "explanation": ", ".join(reasons) if reasons else "Resource behavior aligns with learned operational baseline",
            "metrics": self.metrics
        }

