"""
Gate 3 Verification Tests: Explainable AI (SHAP & LIME)
"""

import os
import sys

# Ensure project root is on sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.explainability.xai_engine import ExplainableAIEngine


def test_shap_explanation_generation():
    xai = ExplainableAIEngine()
    features = {
        "Project_Complexity_NLP": 88.0,
        "SEC_Avg_Practical": 92.0,
        "DSC_Avg_Core": 58.0,
        "Study_to_Gaming_Ratio": 1.2,
        "INP_Avg_Internship": 85.0,
        "AEC_Avg_Ability": 60.0,
        "VEC_Avg_Values": 70.0,
        "Burnout_Risk": 0.0,
    }
    explanation = xai.generate_shap_explanation(features)

    assert "shap_features" in explanation
    assert "top_positive_contributors" in explanation
    assert "top_negative_contributors" in explanation
    assert len(explanation["top_positive_contributors"]) > 0
    print("[PASS] test_shap_explanation_generation")


def test_lime_rules_generation():
    xai = ExplainableAIEngine()
    student_rec = {
        "Project_Score": 88.0,
        "Study_to_Gaming_Ratio": 0.3,
        "Burnout_Risk": 1
    }
    lime_out = xai.generate_lime_explanation(student_rec)
    assert len(lime_out["active_rules"]) >= 2
    assert lime_out["confidence"] > 0.8
    print("[PASS] test_lime_rules_generation")


if __name__ == "__main__":
    print("Running Gate 3 XAI Tests...")
    test_shap_explanation_generation()
    test_lime_rules_generation()
    print("All Gate 3 tests passed successfully!")
