#!/usr/bin/env python3
"""
NeuroOS Setup Script
Verifies Python dependencies, initializes SQLite database tables, and trains baseline ML models.
"""
import os
import sys

# Ensure project root is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

def run_setup():
    print("=" * 60)
    print(" NEUROOS SETUP & SYSTEM VERIFICATION")
    print("=" * 60)

    # 1. Initialize Database
    print("\n[1/3] Initializing SQLite database...")
    from backend.database import init_db
    init_db()
    print("✓ SQLite database initialized successfully at ./data/neuroos.db")

    # 2. Train baseline Machine Learning models
    print("\n[2/3] Training Machine Learning prediction & anomaly models...")
    from backend.ml_engine.model_training import ModelTrainingPipeline
    res = ModelTrainingPipeline.train_all_models()
    if res.get("success"):
        print("✓ Models trained and evaluated successfully:")
        print(f"  • CPU Predictor: Random Forest (Samples: {res['samples_count']})")
        print(f"  • Workload Classifier: Accuracy = {res['workload_classification']['metrics']['evaluation']['accuracy'] * 100:.1f}%")
        print("  • Saved model artifacts stored in ./backend/models/saved_models/")
    else:
        print(f"⚠️ Model training warning: {res.get('message')}")

    # 3. Check Groq Configuration
    print("\n[3/3] Checking Groq LLM configuration...")
    from backend.config import settings
    if settings.GROQ_API_KEY:
        print(f"✓ Groq API Key detected. Active model: {settings.GROQ_MODEL}")
    else:
        print("ℹ️ Groq API Key not yet configured. NeuroOS will operate with its high-speed offline deterministic core.")
        print("  You can add your key anytime in .env or via the Settings page in the desktop UI.")

    print("\n" + "=" * 60)
    print(" Setup Complete! Start NeuroOS using: python scripts/run_neuroos.py")
    print("=" * 60)

if __name__ == "__main__":
    run_setup()

