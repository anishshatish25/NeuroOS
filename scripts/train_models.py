#!/usr/bin/env python3
"""
NeuroOS Model Training Script
Gathers system metrics and trains CPU Regressor, RAM Regressor, Workload Classifier, and Isolation Forest Anomaly Detector.
"""
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from backend.ml_engine.model_training import ModelTrainingPipeline

def main():
    print("Starting NeuroOS Machine Learning training pipeline...")
    results = ModelTrainingPipeline.train_all_models()
    print("Training finished.")
    print("Results Summary:")
    print("Data Source:", results.get("data_source"))
    print("Samples:", results.get("samples_count"))
    if "workload_classification" in results:
        eval_metrics = results["workload_classification"]["metrics"]["evaluation"]
        print("Workload Classification Metrics:")
        print(f"  Accuracy:  {eval_metrics['accuracy']:.4f}")
        print(f"  Precision: {eval_metrics['precision']:.4f}")
        print(f"  Recall:    {eval_metrics['recall']:.4f}")
        print(f"  F1 Score:  {eval_metrics['f1_score']:.4f}")
    if "cpu_prediction" in results:
        cpu_metrics = results["cpu_prediction"]["metrics"]
        print("CPU Prediction Metrics:")
        print("  Random Forest MAE:", cpu_metrics.get("random_forest", {}).get("mae"))
        print("  Linear Baseline R2:", cpu_metrics.get("baseline_linear", {}).get("r2_score"))

if __name__ == "__main__":
    main()

