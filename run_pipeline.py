"""
Tier 1 Data Engineering & Synthetic Data Pipeline Runner (SIEAS)

Usage:
    python run_pipeline.py [--raw_path data/raw/data (1).xlsx] [--n_synthetic 1000]
"""

import os
import sys
import argparse
import logging
import pandas as pd

from src.data.ingestion import load_student_data, validate_schema
from src.data.preprocessing import clean_and_preprocess_data
from src.data.feature_engineering import compute_engineered_features
from src.data.synthetic_generator import generate_synthetic_data, save_processed_datasets

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger("run_pipeline")


def run_tier1_pipeline(
    raw_data_path: str = "data/raw/data (1).xlsx",
    n_synthetic_samples: int = 1000,
    parquet_out: str = "data/processed/processed_features.parquet",
    csv_out: str = "data/processed/feature_matrix.csv"
) -> pd.DataFrame:
    """
    Executes the complete Tier 1 Data Pipeline:
    Ingestion -> Preprocessing -> Feature Engineering -> Synthetic Generation -> Output Export
    """
    logger.info("=== STARTING TIER 1 DATA ENGINEERING PIPELINE ===")

    # 1. Ingestion
    logger.info(f"Step 1/5: Loading raw student data from {raw_data_path}...")
    df_raw = load_student_data(raw_data_path)
    logger.info(f"Loaded raw dataset shape: {df_raw.shape}")

    # 2. Validation
    logger.info("Step 2/5: Validating schema requirements...")
    is_valid = validate_schema(df_raw)
    if not is_valid:
        logger.warning("Validation returned warnings, but pipeline will proceed with fallback defaults.")

    # 3. Preprocessing & Cleaning
    logger.info("Step 3/5: Running SHA-256 anonymization, median imputer, KNN imputer & categorical encoding...")
    df_preprocessed = clean_and_preprocess_data(df_raw, anonymize=True)
    logger.info(f"Preprocessed dataset shape: {df_preprocessed.shape}")

    # 4. Feature Engineering & Course Taxonomy
    logger.info("Step 4/5: Engineering ratios, burnout risk, and course taxonomy averages (DSC, AEC, SEC, VEC, INP)...")
    df_features = compute_engineered_features(df_preprocessed)
    logger.info(f"Engineered feature set shape: {df_features.shape}")

    # 5. Synthetic Data Augmentation & Export
    logger.info(f"Step 5/5: Augmenting dataset with {n_synthetic_samples} synthetic student profiles...")
    df_final = generate_synthetic_data(df_features, n_samples=n_synthetic_samples)
    
    save_processed_datasets(df_final, parquet_path=parquet_out, csv_path=csv_out)
    logger.info(f"Final augmented dataset shape: {df_final.shape}")
    logger.info("=== TIER 1 PIPELINE COMPLETED SUCCESSFULLY ===")
    return df_final


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run SIEAS Tier 1 Data Engineering Pipeline")
    parser.add_argument("--raw_path", type=str, default="data/raw/data (1).xlsx", help="Path to raw dataset")
    parser.add_argument("--n_synthetic", type=int, default=1000, help="Number of synthetic samples to generate")
    args = parser.parse_args()

    if not os.path.exists(args.raw_path):
        fallback_path = "d:\\Internship\\arpit\\documents\\data (1).xlsx"
        if os.path.exists(fallback_path):
            args.raw_path = fallback_path

    run_tier1_pipeline(raw_data_path=args.raw_path, n_synthetic_samples=args.n_synthetic)
