import os
import joblib
import numpy as np
import pandas as pd
from typing import Dict, Any, Optional
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from backend.config import settings
from backend.ml_engine.evaluation import ModelEvaluator

MODEL_PATH = os.path.join(settings.ML_MODELS_DIR, "workload_classifier.joblib")

class WorkloadClassifier:
    CLASSES = ["Low Activity", "CPU Intensive", "Memory Intensive", "Balanced Workload"]

    def __init__(self):
        self.model: Optional[RandomForestClassifier] = None
        self.metrics: Dict[str, Any] = {}
        self.feature_names = ["cpu_percent", "memory_percent", "process_count", "disk_percent"]
        self.load_model()

    def load_model(self) -> bool:
        if os.path.exists(MODEL_PATH):
            try:
                data = joblib.load(MODEL_PATH)
                self.model = data.get("model")
                self.metrics = data.get("metrics", {})
                return True
            except Exception as e:
                print(f"Error loading Workload Classifier: {e}")
        return False

    @staticmethod
    def assign_ground_truth_label(row) -> str:
        cpu = row["cpu_percent"]
        ram = row["memory_percent"]
        if cpu < 25.0 and ram < 55.0:
            return "Low Activity"
        elif cpu >= 55.0 and ram < 70.0:
            return "CPU Intensive"
        elif ram >= 70.0 and cpu < 55.0:
            return "Memory Intensive"
        else:
            return "Balanced Workload"

    def train(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Trains Random Forest Classifier to categorize system computational load."""
        if len(df) < 20:
            return {"success": False, "message": "Need at least 20 historical points for classification."}

        df_workload = df.copy()
        df_workload["label"] = df_workload.apply(self.assign_ground_truth_label, axis=1)

        X = df_workload[self.feature_names]
        y = df_workload["label"]

        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.25, random_state=42)

        clf = RandomForestClassifier(n_estimators=100, max_depth=6, random_state=42)
        clf.fit(X_train, y_train)
        y_pred = clf.predict(X_test)

        metrics = ModelEvaluator.evaluate_classification(y_test.values, y_pred)
        self.model = clf
        self.metrics = {
            "evaluation": metrics,
            "classes": list(clf.classes_),
            "training_samples": len(X_train),
            "test_samples": len(X_test)
        }

        os.makedirs(settings.ML_MODELS_DIR, exist_ok=True)
        joblib.dump({"model": clf, "metrics": self.metrics, "features": self.feature_names}, MODEL_PATH)

        return {"success": True, "metrics": self.metrics}

    def classify(self, cpu: float, memory: float, processes: int, disk: float) -> Dict[str, Any]:
        """Classifies the current system workload."""
        if self.model is None:
            # Deterministic fallback
            fallback_label = self.assign_ground_truth_label({"cpu_percent": cpu, "memory_percent": memory})
            return {
                "workload_class": fallback_label,
                "probabilities": {fallback_label: 1.0},
                "is_model_trained": False,
                "model": "rule_based_fallback"
            }

        feat_vector = pd.DataFrame([[cpu, memory, processes, disk]], columns=self.feature_names)
        pred_label = self.model.predict(feat_vector)[0]
        probs = self.model.predict_proba(feat_vector)[0]
        prob_dict = {cls: round(float(prob), 3) for cls, prob in zip(self.model.classes_, probs)}

        return {
            "workload_class": pred_label,
            "probabilities": prob_dict,
            "is_model_trained": True,
            "model": "RandomForestClassifier",
            "evaluation": self.metrics.get("evaluation", {})
        }

