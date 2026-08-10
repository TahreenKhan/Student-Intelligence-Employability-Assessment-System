"""
Gate 2 Verification Tests: NLP Engine & DSSI Calculator
"""

import os
import sys

# Ensure project root is on sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import pytest
from src.models.nlp_engine import HuggingFaceNLPEngine
from src.models.dssi_engine import compute_dssi, get_student_tier, compute_batch_dssi
from src.models.evaluate_models import benchmark_all_models
from src.models.train_ml import TabularMLSuite, prepare_model_dataset
from src.models.train_dl import DeepLearningSuite
import pandas as pd
import numpy as np


def test_nlp_embedding_and_scoring():
    nlp_engine = HuggingFaceNLPEngine()
    text = "Advanced full-stack microservices distributed system architecture with PyTorch deep learning AI models, Docker, Kubernetes deployment, PostgreSQL, and REST APIs."
    result = nlp_engine.score_project_description(text, "https://github.com/test/microservices-ai-model")
    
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
    # Test Tier-2 Practical Gem: High Practical (90) + Low Academic (60)
    res_tier2 = compute_dssi(acad_score=60.0, proj_score=90.0, intern_score=80.0, extra_score=70.0)
    assert res_tier2["tier"] == "Tier-2"
    assert "Practical Gem" in res_tier2["tier_label"]
    assert res_tier2["dssi_score"] == 75.0

    # Test Tier-2 Practical Gem edge case: High Practical (80) + Moderate Academic (70)
    res_tier2_mod = compute_dssi(acad_score=70.0, proj_score=80.0, intern_score=70.0, extra_score=60.0)
    assert res_tier2_mod["tier"] == "Tier-2"
    assert "Practical Gem" in res_tier2_mod["tier_label"]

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


def test_prepare_model_dataset_target_validation():
    # 1. Missing Academic_Risk_Label raises ValueError
    df_missing_target = pd.DataFrame({
        "Academic_Score": [80.0, 70.0],
        "feat_1": [1.0, 2.0]
    })
    with pytest.raises(ValueError, match="Academic_Risk_Label"):
        prepare_model_dataset(df_missing_target)

    # 2. Target_Tier present but Academic_Risk_Label missing: must raise ValueError (cannot silently become target)
    df_tier_only = pd.DataFrame({
        "Target_Tier": [1, 2],
        "feat_1": [1.0, 2.0]
    })
    with pytest.raises(ValueError, match="Academic_Risk_Label"):
        prepare_model_dataset(df_tier_only)

    # 3. Valid dataset with Academic_Risk_Label extracts exact target y and excludes Target_Tier/Academic_Risk_Label from X
    df_valid = pd.DataFrame({
        "Academic_Risk_Label": [0, 1],
        "Target_Tier": [1, 2],
        "Academic_Score": [85.0, 65.0],
        "feat_1": [10.0, 20.0]
    })
    X, y = prepare_model_dataset(df_valid)
    assert list(y.values) == [0, 1]
    assert "Academic_Risk_Label" not in X.columns
    assert "Target_Tier" not in X.columns
    assert "Academic_Score" not in X.columns
    assert "feat_1" in X.columns
    print("[PASS] test_prepare_model_dataset_target_validation")


def test_model_benchmarks_compliance():
    benchmarks = benchmark_all_models()
    assert len(benchmarks["models"]) >= 14
    assert benchmarks["overall_f1_target_met"] is True
    assert "PASSED" in benchmarks["nfr_02_status"]
    print("[PASS] test_model_benchmarks_compliance")


def test_live_nfr_02_benchmark_isolation():
    # Verify that live results are parsed and NFR-02 status is calculated based on top live tabular model
    live_results = {
        "RandomForest": {"accuracy": 0.925, "f1_score": 0.9210, "precision": 0.923, "recall": 0.921},
        "LogisticRegression": {"accuracy": 0.822, "f1_score": 0.817, "precision": 0.82, "recall": 0.817},
        "XGBoost": {"accuracy": 0.942, "f1_score": 0.9380, "precision": 0.94, "recall": 0.938},
    }
    benchmarks = benchmark_all_models(live_results)
    assert len(benchmarks["models"]) >= 14
    assert benchmarks["top_performing_model"] == "XGBoost"
    assert benchmarks["top_live_f1"] == 0.9380
    assert benchmarks["overall_f1_target_met"] is True
    assert "PASSED" in benchmarks["nfr_02_status"]
    print("[PASS] test_live_nfr_02_benchmark_isolation")


if __name__ == "__main__":
    print("Running Gate 2 Model Tests...")
    test_nlp_embedding_and_scoring()
    test_dssi_calculation_and_tiers()
    test_ml_and_dl_suites()
    test_prepare_model_dataset_target_validation()
    test_model_benchmarks_compliance()
    test_live_nfr_02_benchmark_isolation()
    print("All Gate 2 tests passed successfully!")

