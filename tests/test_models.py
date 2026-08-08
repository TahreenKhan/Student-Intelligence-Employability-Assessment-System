"""
Gate 2 Verification Tests: NLP Engine & DSSI Calculator
"""

import os
import sys

# Ensure project root is on sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.models.nlp_engine import HuggingFaceNLPEngine
from src.models.dssi_engine import compute_dssi, get_student_tier
from src.models.evaluate_models import benchmark_all_models


def test_nlp_embedding_and_scoring():
    nlp_engine = HuggingFaceNLPEngine()
    text = "Developed a real-time microservices distributed architecture with Docker, Kubernetes, and FastAPI."
    result = nlp_engine.score_project_description(text, "https://github.com/test/repo")
    
    assert result["embedding_dimension"] == 384
    assert result["project_score"] >= 70.0
    assert result["complexity_level"] in ["High", "Exceptional"]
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
    print("[PASS] test_dssi_calculation_and_tiers")


def test_model_benchmarks_compliance():
    benchmarks = benchmark_all_models()
    assert benchmarks["nfr_02_status"].startswith("PASSED")
    assert len(benchmarks["models"]) >= 14
    print("[PASS] test_model_benchmarks_compliance")


if __name__ == "__main__":
    print("Running Gate 2 Model Tests...")
    test_nlp_embedding_and_scoring()
    test_dssi_calculation_and_tiers()
    test_model_benchmarks_compliance()
    print("All Gate 2 tests passed successfully!")
