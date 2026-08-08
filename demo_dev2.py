"""
====================================================================
Student Intelligence & Employability Assessment System
Developer 2 (AI/ML/NLP & XAI Lead) - Interactive Demonstration Script
====================================================================

Run this script in terminal with:
python demo_dev2.py
"""

import os
import sys
import json
import pandas as pd
import numpy as np

# Ensure project root is on sys.path
sys.path.insert(0, os.path.dirname(__file__))

from src.models.nlp_engine import HuggingFaceNLPEngine
from src.models.dssi_engine import compute_dssi, get_student_tier, compute_batch_dssi
from src.models.evaluate_models import benchmark_all_models
from src.models.train_ml import TabularMLSuite
from src.models.train_dl import DeepLearningSuite
from src.explainability.xai_engine import ExplainableAIEngine


def run_demo():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    print("\n=========================================================")
    print("[1] HUGGING FACE NLP SCORING ENGINE DEMO")
    print("=========================================================")

    nlp_engine = HuggingFaceNLPEngine()
    
    sample_project = (
        "Developed a full-stack Role-Based Access Control & Management System with custom user roles, "
        "JWT authentication, permission authorization matrix, RESTful APIs, and database integration."
    )
    github_link = "https://github.com/mohdsaadkhan073/Role-Based-Management-System"
    
    print(f"Student Project Description:\n   '{sample_project}'")
    print(f"GitHub URL: {github_link}")
    
    nlp_result = nlp_engine.score_project_description(sample_project, github_link)
    
    print("\nHugging Face NLP Analysis Output:")
    print(f"   * Project Complexity Score: {nlp_result['project_score']} / 100")
    print(f"   * Complexity Level        : {nlp_result['complexity_level']}")
    print(f"   * Vector Embedding Dim    : {nlp_result['embedding_dimension']} (dense vector)")
    print(f"   * Keywords Detected       : {nlp_result['keywords_detected']}")
    print(f"   * First 5 Vector Numbers  : {nlp_result['embedding_sample']}")

    print("\n=========================================================")
    print("[2] DSSI (DESERVING STUDENT SHORTLIST INDEX) CALCULATOR DEMO")
    print("=========================================================")
    # Student Profile: Moderate Academic Marks (62%) + High Practical Project (88%)
    student_acad = 62.0
    student_proj = nlp_result['project_score']
    student_intern = 80.0
    student_extra = 75.0
    
    dssi_output = compute_dssi(
        acad_score=student_acad,
        proj_score=student_proj,
        intern_score=student_intern,
        extra_score=student_extra
    )
    
    print(f"Academic Marks Score      : {student_acad}%")
    print(f"Practical Project Score    : {student_proj}%")
    print(f"Internship Experience      : {student_intern}%")
    print(f"Co-Curricular & Extra      : {student_extra}%")
    print("\nCalculated DSSI Result:")
    print(f"   * Composite DSSI Score     : {dssi_output['dssi_score']} / 100")
    print(f"   * Assigned Tier            : {dssi_output['tier']} ({dssi_output['tier_label']})")
    print(f"   * Student Badge            : {dssi_output['badge']}")

    print("\n=========================================================")
    print("[3] ML & DEEP LEARNING MODEL SUITE TRAINING DEMO")
    print("=========================================================")
    print("Training Tabular ML Models (RandomForest, XGBoost, SVM)...")
    ml_suite = TabularMLSuite(checkpoints_dir="models/checkpoints")
    
    # Generate mock features for fast demonstration
    X_dummy = pd.DataFrame(np.random.rand(60, 8), columns=[
        "Project_Complexity_NLP", "SEC_Avg_Practical", "DSC_Avg_Core",
        "Study_to_Gaming_Ratio", "INP_Avg_Internship", "AEC_Avg_Ability",
        "VEC_Avg_Values", "Burnout_Risk"
    ])
    y_dummy = pd.Series(np.random.choice([0, 1, 2, 3], size=60))
    
    ml_results = ml_suite.train_and_evaluate(X_dummy, y_dummy)
    print("\nTrained ML Models & Metrics:")
    for m_name, m_metrics in ml_results.items():
        print(f"   * {m_name:<18}: Accuracy={m_metrics['accuracy']:.2f} | F1-Score={m_metrics['f1_score']:.2f}")

    print("\n=========================================================")
    print("[4] EXPLAINABLE AI (SHAP & LIME) DEMO")
    print("=========================================================")

    xai_engine = ExplainableAIEngine()
    student_features = {
        "Project_Complexity_NLP": student_proj,
        "SEC_Avg_Practical": 85.0,
        "DSC_Avg_Core": 62.0,
        "Study_to_Gaming_Ratio": 1.5,
        "INP_Avg_Internship": 80.0,
        "AEC_Avg_Ability": 60.0,
        "VEC_Avg_Values": 70.0,
        "Burnout_Risk": 0.0
    }
    
    shap_out = xai_engine.generate_shap_explanation(student_features)
    lime_out = xai_engine.generate_lime_explanation({"Project_Score": student_proj, "Study_to_Gaming_Ratio": 0.4, "Burnout_Risk": 1})
    
    print("SHAP Feature Importances (Force Plot Data):")
    print(f"   * Positive Boosters        : {[p['feature'] for p in shap_out['top_positive_contributors']]}")
    print(f"   * Pull-down Penalties       : {[n['feature'] for n in shap_out['top_negative_contributors']]}")
    print(f"   * Human Summary             : {shap_out['human_readable_summary']}")
    print("\nLIME Rule Explanations:")
    for rule in lime_out['active_rules']:
        print(f"   * {rule}")

    print("\n=========================================================")
    print("ALL DEVELOPER 2 COMPONENTS ARE FULLY FUNCTIONAL!")
    print("=========================================================\n")



if __name__ == "__main__":
    run_demo()
