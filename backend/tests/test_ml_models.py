import numpy as np
import pandas as pd
from backend.ml_engine.evaluation import ModelEvaluator
from backend.ml_engine.cpu_prediction import CPUPredictor
from backend.ml_engine.memory_prediction import MemoryPredictor
from backend.ml_engine.workload_classifier import WorkloadClassifier
from backend.ml_engine.anomaly_detection import MLAnomalyDetector

def test_evaluation_metrics():
    y_true = np.array([10.0, 20.0, 30.0, 40.0])
    y_pred = np.array([11.0, 19.0, 31.0, 39.0])
    reg = ModelEvaluator.evaluate_regression(y_true, y_pred)
    assert reg["mae"] == 1.0
    assert reg["rmse"] == 1.0
    assert reg["r2_score"] > 0.9

    c_true = np.array([0, 1, 1, 0])
    c_pred = np.array([0, 1, 1, 0])
    clf = ModelEvaluator.evaluate_classification(c_true, c_pred)
    assert clf["accuracy"] == 1.0
    assert clf["f1_score"] == 1.0

def test_cpu_predictor():
    predictor = CPUPredictor()
    pred = predictor.predict([25.0, 30.0, 35.0], memory_percent=55.0, process_count=120)
    assert "predicted_cpu" in pred
    assert 0.0 <= pred["predicted_cpu"] <= 100.0

def test_memory_predictor():
    predictor = MemoryPredictor()
    pred = predictor.predict([50.0, 52.0, 51.0], cpu_percent=25.0, process_count=110)
    assert "predicted_ram" in pred
    assert 0.0 <= pred["predicted_ram"] <= 100.0

def test_workload_classifier():
    classifier = WorkloadClassifier()
    res = classifier.classify(cpu=15.0, memory=40.0, processes=100, disk=50.0)
    assert "workload_class" in res
    assert res["workload_class"] in WorkloadClassifier.CLASSES

def test_anomaly_detector():
    detector = MLAnomalyDetector()
    res_normal = detector.detect(cpu=20.0, memory=45.0, disk=50.0, processes=120)
    assert "is_anomaly" in res_normal
    assert "anomaly_score" in res_normal

