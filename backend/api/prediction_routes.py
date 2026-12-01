import datetime
from fastapi import APIRouter
from backend.monitoring.cpu_monitor import CPUMonitor
from backend.monitoring.memory_monitor import MemoryMonitor
from backend.monitoring.disk_monitor import DiskMonitor
from backend.ml_engine.cpu_prediction import CPUPredictor
from backend.ml_engine.memory_prediction import MemoryPredictor
from backend.ml_engine.workload_classifier import WorkloadClassifier
from backend.ml_engine.anomaly_detection import MLAnomalyDetector
from backend.ml_engine.model_training import ModelTrainingPipeline
from backend.database import SessionLocal, MLPredictionLog
import psutil

router = APIRouter(prefix="/api/predictions", tags=["ML Predictions"])

# Cache model instances so joblib only loads from disk once per server run
_cpu_predictor = None
_mem_predictor = None
_workload_clf = None
_anomaly_det = None


def _get_models():
    global _cpu_predictor, _mem_predictor, _workload_clf, _anomaly_det
    if _cpu_predictor is None:
        _cpu_predictor = CPUPredictor()
    if _mem_predictor is None:
        _mem_predictor = MemoryPredictor()
    if _workload_clf is None:
        _workload_clf = WorkloadClassifier()
    if _anomaly_det is None:
        _anomaly_det = MLAnomalyDetector()
    return _cpu_predictor, _mem_predictor, _workload_clf, _anomaly_det


def _log_prediction(target_metric: str, model_name: str,
                    predicted_value=None, predicted_label=None):
    db = SessionLocal()
    try:
        db.add(MLPredictionLog(
            timestamp=datetime.datetime.utcnow(),
            target_metric=target_metric,
            model_name=model_name,
            predicted_value=float(predicted_value) if predicted_value is not None else None,
            predicted_label=str(predicted_label) if predicted_label is not None else None,
        ))
        db.commit()
    except Exception:
        db.rollback()
    finally:
        db.close()


@router.get("/all")
def get_all_predictions():
    cpu_info = CPUMonitor.get_cpu_info()
    mem_info = MemoryMonitor.get_memory_info()
    disk_info = DiskMonitor.get_disk_info()

    curr_cpu = cpu_info["overall_percent"]
    curr_ram = mem_info["ram"]["percent"]
    curr_disk = disk_info["summary"]["percent"]
    # Fast process count — no per-process attribute scan
    try:
        procs = len(list(psutil.process_iter()))
    except Exception:
        procs = 100

    cpu_pred_m, mem_pred_m, workload_m, anomaly_m = _get_models()

    cpu_pred = cpu_pred_m.predict([curr_cpu, curr_cpu], curr_ram, procs)
    ram_pred = mem_pred_m.predict([curr_ram, curr_ram], curr_cpu, procs)
    workload = workload_m.classify(curr_cpu, curr_ram, procs, curr_disk)
    anomaly = anomaly_m.detect(curr_cpu, curr_ram, curr_disk, procs)

    try:
        _log_prediction("cpu_next_minute", "RandomForestRegressor",
                        predicted_value=cpu_pred.get("predicted_cpu"))
        _log_prediction("memory_next_minute", "RandomForestRegressor",
                        predicted_value=ram_pred.get("predicted_ram"))
        _log_prediction("workload_class", "RandomForestClassifier",
                        predicted_label=workload.get("workload_class"))
        _log_prediction("anomaly_score", "IsolationForest",
                        predicted_value=1 if anomaly.get("is_anomaly") else 0,
                        predicted_label="anomaly" if anomaly.get("is_anomaly") else "normal")
    except Exception:
        pass

    return {
        "success": True,
        "current_state": {
            "cpu_percent": curr_cpu,
            "memory_percent": curr_ram,
            "disk_percent": curr_disk,
            "process_count": procs
        },
        "predictions": {
            "cpu": cpu_pred,
            "memory": ram_pred,
            "workload": workload,
            "anomaly": anomaly
        }
    }


@router.post("/train")
def retrain_models():
    global _cpu_predictor, _mem_predictor, _workload_clf, _anomaly_det
    res = ModelTrainingPipeline.train_all_models()
    # Reload cached instances after retraining
    _cpu_predictor = CPUPredictor()
    _mem_predictor = MemoryPredictor()
    _workload_clf = WorkloadClassifier()
    _anomaly_det = MLAnomalyDetector()
    return res


@router.get("/history")
def get_prediction_history(limit: int = 50):
    db = SessionLocal()
    try:
        rows = (db.query(MLPredictionLog)
                .order_by(MLPredictionLog.timestamp.desc())
                .limit(limit)
                .all())
        return {
            "success": True,
            "predictions": [
                {
                    "id": r.id,
                    "timestamp": r.timestamp.isoformat(),
                    "target_metric": r.target_metric,
                    "model_name": r.model_name,
                    "predicted_value": r.predicted_value,
                    "predicted_label": r.predicted_label,
                }
                for r in rows
            ]
        }
    finally:
        db.close()
