import os
import datetime
import numpy as np
import pandas as pd
from typing import Dict, Any
from backend.database import SessionLocal, SystemMetricHistory
from backend.ml_engine.cpu_prediction import CPUPredictor
from backend.ml_engine.memory_prediction import MemoryPredictor
from backend.ml_engine.workload_classifier import WorkloadClassifier
from backend.ml_engine.anomaly_detection import MLAnomalyDetector

class ModelTrainingPipeline:
    @staticmethod
    def generate_synthetic_telemetry(n_samples: int = 240) -> pd.DataFrame:
        """
        Generates realistic time-series system telemetry simulating background desktop activity,
        bursts of compiler/browser workload, idle periods, and memory allocations.
        Ensures realistic serial correlation and lag structure.
        """
        np.random.seed(42)
        time_steps = pd.date_range(end=datetime.datetime.utcnow(), periods=n_samples, freq="15s")
        
        # Base CPU signal with diurnal / work bursts
        t = np.linspace(0, 4 * np.pi, n_samples)
        cpu_base = 15.0 + 10.0 * np.sin(t) + np.random.normal(0, 4.0, n_samples)
        # Add a few realistic burst activities (e.g. running build, opening IDE)
        cpu_base[40:60] += 45.0
        cpu_base[120:140] += 35.0
        cpu_base[190:210] += 50.0
        cpu_percent = np.clip(cpu_base, 3.0, 98.0)

        # Base RAM signal (smooth with incremental allocations)
        ram_base = 45.0 + 8.0 * np.sin(t * 0.5) + np.random.normal(0, 1.5, n_samples)
        ram_base[50:150] += 20.0
        ram_percent = np.clip(ram_base, 20.0, 94.0)

        # Disk percent steady with minor reads
        disk_percent = np.clip(55.0 + np.random.normal(0, 0.2, n_samples), 10.0, 99.0)

        # Process count
        process_count = np.clip(120 + (cpu_percent * 0.8) + np.random.normal(0, 5, n_samples), 60, 350).astype(int)

        # Network MB
        net_sent = np.clip(np.random.exponential(1.5, n_samples), 0.1, 50.0)
        net_recv = np.clip(np.random.exponential(3.0, n_samples), 0.2, 100.0)

        df = pd.DataFrame({
            "timestamp": time_steps,
            "cpu_percent": np.round(cpu_percent, 2),
            "memory_percent": np.round(ram_percent, 2),
            "disk_percent": np.round(disk_percent, 2),
            "process_count": process_count,
            "net_sent_mb": np.round(net_sent, 2),
            "net_recv_mb": np.round(net_recv, 2)
        })
        return df

    @classmethod
    def train_all_models(cls, force_synthetic_if_empty: bool = True) -> Dict[str, Any]:
        """
        Gathers system historical metrics from database or populates baseline telemetry,
        and trains CPU, RAM, Workload, and Anomaly detection models.
        """
        db = SessionLocal()
        try:
            records = db.query(SystemMetricHistory).order_by(SystemMetricHistory.timestamp.asc()).all()
            if len(records) >= 30:
                data = [
                    {
                        "timestamp": r.timestamp,
                        "cpu_percent": r.cpu_percent,
                        "memory_percent": r.memory_percent,
                        "disk_percent": r.disk_percent,
                        "process_count": r.process_count,
                        "net_sent_mb": r.net_sent_mb,
                        "net_recv_mb": r.net_recv_mb
                    }
                    for r in records
                ]
                df = pd.DataFrame(data)
                data_source = "real_db_history"
            else:
                if force_synthetic_if_empty:
                    df = cls.generate_synthetic_telemetry(n_samples=250)
                    # Also persist some of this baseline to DB for continuity
                    for _, row in df.iloc[-60:].iterrows():
                        entry = SystemMetricHistory(
                            timestamp=row["timestamp"],
                            cpu_percent=row["cpu_percent"],
                            memory_percent=row["memory_percent"],
                            disk_percent=row["disk_percent"],
                            process_count=int(row["process_count"]),
                            net_sent_mb=row["net_sent_mb"],
                            net_recv_mb=row["net_recv_mb"]
                        )
                        db.add(entry)
                    db.commit()
                    data_source = "synthetic_baseline_telemetry"
                else:
                    return {"success": False, "message": "Insufficient data in database to train models."}

            # Train CPU Predictor
            cpu_model = CPUPredictor()
            cpu_res = cpu_model.train(df)

            # Train RAM Predictor
            ram_model = MemoryPredictor()
            ram_res = ram_model.train(df)

            # Train Workload Classifier
            clf_model = WorkloadClassifier()
            clf_res = clf_model.train(df)

            # Train Anomaly Detector
            ano_model = MLAnomalyDetector()
            ano_res = ano_model.train(df)

            return {
                "success": True,
                "data_source": data_source,
                "samples_count": len(df),
                "cpu_prediction": cpu_res,
                "ram_prediction": ram_res,
                "workload_classification": clf_res,
                "anomaly_detection": ano_res
            }
        finally:
            db.close()

