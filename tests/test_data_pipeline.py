"""
Gate 1 Verification Tests: Data Pipeline & Augmentation
Tests ingestion, schema validation, feature engineering, and synthetic data generation.
"""

import os
import sys
import pandas as pd
import numpy as np

# Ensure project root is on sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.data.ingestion import validate_schema
from src.data.preprocessing import clean_and_preprocess_data, anonymize_identifiers
from src.data.feature_engineering import compute_engineered_features, compute_course_category_averages
from src.data.synthetic_generator import generate_synthetic_data


def get_sample_dataframe() -> pd.DataFrame:
    data = {
        "Name of Student": ["Aarav Sharma", "Priya Patel"],
        "Roll ID": ["STU101", "STU102"],
        "Study_time": [3.5, 5.0],
        "Gaming_Time": [2.0, 0.5],
        "Travel_time": [3.5, 0.5],
        "Sleep Duration": [5.5, 7.5],
        "DSC_Score": [60.0, 85.0],
        "AEC_Score": [65.0, 88.0],
        "SEC_Score": [90.0, 92.0],
        "VEC_Score": [70.0, 80.0],
        "INP_Score": [88.0, 90.0],
        "Gender": ["Male", "Female"],
    }
    return pd.DataFrame(data)


def test_schema_validation():
    df = get_sample_dataframe()
    is_valid = validate_schema(df)
    assert is_valid is True
    print("[PASS] test_schema_validation")


def test_anonymization():
    df = get_sample_dataframe()
    anonymized = anonymize_identifiers(df)
    assert anonymized["Name of Student"].iloc[0] != "Aarav Sharma"
    assert len(anonymized["Roll ID"].iloc[0]) <= 12
    print("[PASS] test_anonymization")


def test_feature_engineering_and_ratios():
    df = get_sample_dataframe()
    fe_df = compute_engineered_features(df)
    assert "Study_to_Gaming_Ratio" in fe_df.columns
    assert "Burnout_Risk" in fe_df.columns
    assert "DSC_Avg" in fe_df.columns
    assert "SEC_Avg" in fe_df.columns
    # Verify student 1 has burnout risk (Travel > 3 and Sleep < 6)
    assert fe_df["Burnout_Risk"].iloc[0] == 1
    # Verify student 2 has no burnout risk
    assert fe_df["Burnout_Risk"].iloc[1] == 0
    print("[PASS] test_feature_engineering_and_ratios")


def test_synthetic_data_generation():
    df = get_sample_dataframe()
    fe_df = compute_engineered_features(df)
    augmented_df = generate_synthetic_data(fe_df, n_samples=50)
    assert len(augmented_df) == len(fe_df) + 50
    assert not augmented_df.isnull().all().any()
    print("[PASS] test_synthetic_data_generation")


if __name__ == "__main__":
    print("Running Gate 1 Data Pipeline Tests...")
    test_schema_validation()
    test_anonymization()
    test_feature_engineering_and_ratios()
    test_synthetic_data_generation()
    print("All Gate 1 tests passed successfully!")
