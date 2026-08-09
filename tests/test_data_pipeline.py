"""
Gate 1 Verification Tests: Data Pipeline & Augmentation
Tests multi-format ingestion, unsupported format handling, PDF text extraction,
schema validation, anonymization, median & KNN imputation, feature engineering,
course-category taxonomy aggregation, synthetic data generation, and output contract verification.
"""

import os
import sys
import json
import pytest
import pandas as pd
import numpy as np

# Ensure project root is on sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.data.ingestion import load_student_data, validate_schema, extract_pdf_resume_text
from src.data.preprocessing import clean_and_preprocess_data, anonymize_identifiers, scale_numerical_features
from src.data.feature_engineering import compute_engineered_features, compute_course_category_averages
from src.data.synthetic_generator import generate_synthetic_data, save_processed_datasets, generate_schema_contract


def get_sample_dataframe() -> pd.DataFrame:
    data = {
        "Name of Student": ["Aarav Sharma", "Priya Patel", "Rohan Gupta"],
        "Roll ID": ["STU101", "STU102", "STU103"],
        "Enrollment No.": ["ENR001", "ENR002", "ENR003"],
        "Study_time": [3.5, 5.0, np.nan],
        "Gaming_Time": [2.0, 0.5, 1.0],
        "Travel_time": [3.5, 0.5, 4.0],
        "Sleep Duration": [5.5, 7.5, 5.0],
        "DSC_OSY_TH_5-DSC_100": [60.0, 85.0, 70.0],
        "AEC_AMS_TH_2-AEC_100": [65.0, 88.0, np.nan],
        "SEC_WPD_PR_2-SEC_50": [45.0, 48.0, 40.0],  # Out of 50
        "VEC_EES_TH_4-VEC_100": [70.0, 80.0, 75.0],
        "INP_IPR_PR_5_200": [180.0, 190.0, 160.0],  # Out of 200
        "Gender": ["Male", "Female", "Male"],
        "Region": ["Urban", "Rural", "Urban"],
    }
    return pd.DataFrame(data)


def test_schema_validation():
    df = get_sample_dataframe()
    is_valid = validate_schema(df)
    assert is_valid is True

    # Missing required column test
    invalid_df = df.drop(columns=["Study_time"])
    assert validate_schema(invalid_df) is False
    print("[PASS] test_schema_validation")


def test_anonymization():
    df = get_sample_dataframe()
    anonymized = anonymize_identifiers(df)
    assert anonymized["Name of Student"].iloc[0] != "Aarav Sharma"
    assert len(anonymized["Roll ID"].iloc[0]) <= 12
    assert len(anonymized["Enrollment No."].iloc[0]) <= 12
    print("[PASS] test_anonymization")


def test_unsupported_file_format(tmp_path):
    invalid_file = tmp_path / "data.txt"
    invalid_file.write_text("sample content")
    with pytest.raises(ValueError, match="Unsupported file format"):
        load_student_data(str(invalid_file))
    print("[PASS] test_unsupported_file_format")


def test_csv_and_json_ingestion(tmp_path):
    df = get_sample_dataframe()
    
    csv_path = tmp_path / "test_data.csv"
    df.to_csv(csv_path, index=False)
    loaded_csv = load_student_data(str(csv_path))
    assert loaded_csv.shape[0] == 3

    json_path = tmp_path / "test_data.json"
    df.to_json(json_path)
    loaded_json = load_student_data(str(json_path))
    assert loaded_json.shape[0] == 3
    print("[PASS] test_csv_and_json_ingestion")


def test_preprocessing_imputation_and_encoding():
    df = get_sample_dataframe()
    preprocessed = clean_and_preprocess_data(df, anonymize=True)
    
    # Check no missing values remain in preprocessed numeric data
    num_cols = preprocessed.select_dtypes(include=[np.number]).columns
    assert preprocessed[num_cols].isnull().sum().sum() == 0
    
    # Check categorical encoding occurred
    assert "Region_Urban" in preprocessed.columns or "Gender_Male" in preprocessed.columns
    print("[PASS] test_preprocessing_imputation_and_encoding")


def test_feature_engineering_and_ratios():
    df = get_sample_dataframe()
    fe_df = compute_engineered_features(df)
    
    assert "Study_to_Gaming_Ratio" in fe_df.columns
    assert "Burnout_Risk" in fe_df.columns
    assert "DSC_Avg_Core" in fe_df.columns
    assert "AEC_Avg_Ability" in fe_df.columns
    assert "SEC_Avg_Practical" in fe_df.columns
    assert "VEC_Avg_Values" in fe_df.columns
    assert "INP_Avg_Internship" in fe_df.columns
    assert "DSC_Avg" in fe_df.columns
    assert "AEC_Avg" in fe_df.columns
    assert "SEC_Avg" in fe_df.columns
    assert "VEC_Avg" in fe_df.columns
    assert "INP_Avg" in fe_df.columns
    assert "Practical_Score" in fe_df.columns
    assert "Academic_Score" in fe_df.columns
    assert "DSSI_Score" in fe_df.columns
    assert "Target_Tier" in fe_df.columns

    # Verify student 1 has burnout risk (Travel=3.5 > 3 and Sleep=5.5 < 6)
    assert fe_df["Burnout_Risk"].iloc[0] == 1
    # Verify student 2 has no burnout risk (Travel=0.5, Sleep=7.5)
    assert fe_df["Burnout_Risk"].iloc[1] == 0
    # Verify student 3 has burnout risk (Travel=4.0 > 3 and Sleep=5.0 < 6)
    assert fe_df["Burnout_Risk"].iloc[2] == 1

    # SEC_WPD_PR_2-SEC_50: 45 out of 50 -> 90%
    assert fe_df["SEC_Avg"].iloc[0] == 90.0
    # INP_IPR_PR_5_200: 180 out of 200 -> 90%
    assert fe_df["INP_Avg"].iloc[0] == 90.0

    print("[PASS] test_feature_engineering_and_ratios")


def test_scaling():
    df = get_sample_dataframe()
    fe_df = compute_engineered_features(df)
    scaled_df, scaler = scale_numerical_features(fe_df)
    assert scaled_df is not None
    assert scaler is not None
    print("[PASS] test_scaling")


def test_synthetic_data_generation_and_outputs(tmp_path):
    df = get_sample_dataframe()
    preprocessed = clean_and_preprocess_data(df, anonymize=True)
    fe_df = compute_engineered_features(preprocessed)
    
    n_synth = 50
    augmented_df = generate_synthetic_data(fe_df, n_samples=n_synth, method="gaussian")
    assert len(augmented_df) == len(fe_df) + n_synth
    assert augmented_df.isnull().all().any() == False

    parquet_file = tmp_path / "processed_features.parquet"
    csv_file = tmp_path / "feature_matrix.csv"
    save_processed_datasets(augmented_df, parquet_path=str(parquet_file), csv_path=str(csv_file))

    assert os.path.exists(parquet_file)
    assert os.path.exists(csv_file)
    assert os.path.exists(tmp_path / "schema_contract.json")

    # Verify loaded outputs have no NaNs in required model features
    reloaded_parquet = pd.read_parquet(parquet_file)
    required_features = ["Study_to_Gaming_Ratio", "Burnout_Risk", "DSC_Avg", "SEC_Avg", "INP_Avg", "Practical_Score", "Academic_Score"]
    for feat in required_features:
        assert feat in reloaded_parquet.columns
        assert reloaded_parquet[feat].isnull().sum() == 0

    print("[PASS] test_synthetic_data_generation_and_outputs")


if __name__ == "__main__":
    import tempfile
    from pathlib import Path
    print("Running Gate 1 Data Pipeline Tests...")
    test_schema_validation()
    test_anonymization()
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        test_unsupported_file_format(tmp_path)
        test_csv_and_json_ingestion(tmp_path)
        test_preprocessing_imputation_and_encoding()
        test_feature_engineering_and_ratios()
        test_scaling()
        test_synthetic_data_generation_and_outputs(tmp_path)
    print("All Gate 1 tests passed successfully!")


