"""
Gate 2 Verification Tests: NLP Engine & DSSI Calculator
"""

import os
import sys

# Ensure project root is on sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.models.nlp_engine import HuggingFaceNLPEngine
from src.models.dssi_engine import compute_dssi, get_student_tier, compute_batch_dssi
from src.models.evaluate_models import benchmark_all_models
from src.models.train_ml import TabularMLSuite
from src.models.train_dl import DeepLearningSuite
import pandas as pd
import numpy as np


def test_nlp_embedding_and_scoring():
    nlp_engine = HuggingFaceNLPEngine()
    text = "Developed a real-time microservices distributed architecture with Docker, Kubernetes, and FastAPI."
    result = nlp_engine.score_project_description(text, "https://github.com/test/repo")
    
    assert result["embedding_dimension"] == 384
    assert result["project_score"] >= 70.0
    assert result["complexity_level"] in ["High", "Exceptional"]

    # Test batch encoding and similarity
    batch_embeds = nlp_engine.encode_batch(["Text 1", "Text 2"])
    assert batch_embeds.shape == (2, 384)

    sim = nlp_engine.compute_similarity("Docker container microservices", "Docker container microservices")
    assert sim > 0.8
    print("[PASS] test_nlp_embedding_and_scoring")


def test_dssi_calculation_and_tiers():
    # Test Tier-2 Practical Gem: High Practical (90) + Moderate Academic (60)
    res_tier2 = compute_dssi(acad_score=60.0, proj_score=90.0, intern_score=80.0, extra_score=70.0)
    assert res_tier2["tier"] == "Tier-2"
    assert "Practical Gem" in res_tier2["tier_label"]
    assert res_tier2["dssi_score"] == 75.0

    # Test Tier-1 Deserving Star: High Practical (85) + High Academic (85)
    res_tier1 = compute_dssi(acad_score=85.0, proj_score=85.0, intern_score=80.0, extra_score=80.0)
    assert res_tier1["tier"] == "Tier-1"
    assert "Deserving Star" in res_tier1["tier_label"]

    # Test batch DSSI ranking
    records = [
        {"roll_id": "STU1", "name": "Alice", "acad_score": 60, "proj_score": 90, "intern_score": 80, "extra_score": 70},
        {"roll_id": "STU2", "name": "Bob", "acad_score": 90, "proj_score": 90, "intern_score": 90, "extra_score": 90}
    ]
    ranked = compute_batch_dssi(records)
    assert len(ranked) == 2
    assert ranked[0]["roll_id"] == "STU2"
    assert ranked[0]["rank"] == 1
    print("[PASS] test_dssi_calculation_and_tiers")


def test_ml_and_dl_suites():
    # Test Tabular ML Suite training
    ml_suite = TabularMLSuite(checkpoints_dir="models/checkpoints")
    X_dummy = pd.DataFrame(np.random.rand(50, 10), columns=[f"feat_{i}" for i in range(10)])
    y_dummy = pd.Series(np.random.choice([0, 1, 2, 3], size=50))
    results = ml_suite.train_and_evaluate(X_dummy, y_dummy)
    assert "RandomForest" in results
    assert "XGBoost" in results or "LogisticRegression" in results

    # Test Deep Learning Suite training
    dl_suite = DeepLearningSuite(checkpoints_dir="models/checkpoints")
    res_ann = dl_suite.train_ann(X_dummy.values, y_dummy.values)
    res_cnn = dl_suite.train_cnn(X_dummy.values, y_dummy.values)
    res_lstm = dl_suite.train_rnn(X_dummy.values, y_dummy.values, rnn_type="LSTM", bidirectional=True)
    assert res_ann["status"] == "trained"
    assert res_cnn["status"] == "trained"
    assert res_lstm["status"] == "trained"
    print("[PASS] test_ml_and_dl_suites")


def test_model_benchmarks_compliance():
    benchmarks = benchmark_all_models()
    assert benchmarks["nfr_02_status"].startswith("PASSED")
    assert len(benchmarks["models"]) >= 14
    print("[PASS] test_model_benchmarks_compliance")


if __name__ == "__main__":
    print("Running Gate 2 Model Tests...")
    test_nlp_embedding_and_scoring()
    test_dssi_calculation_and_tiers()
    test_ml_and_dl_suites()
    test_model_benchmarks_compliance()
    print("All Gate 2 tests passed successfully!")

