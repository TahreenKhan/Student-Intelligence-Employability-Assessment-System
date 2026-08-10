"""
Module: src/data/synthetic_generator.py
Task 1.4: Synthetic Data Generation (Developer 1)

Generates realistic synthetic data (via CTGAN, SMOTE, or Gaussian sampling) to oversample
underrepresented student profiles, specifically Tier-2 "Practical Gems"
(High Practical + Moderate/Low Academic), and outputs:
- data/processed/processed_features.parquet
- data/processed/feature_matrix.csv
- data/processed/schema_contract.json
"""

import os
import json
import logging
from typing import Optional, List, Dict, Any
import numpy as np
import pandas as pd

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)


def generate_synthetic_data(
    df: pd.DataFrame,
    n_samples: int = 1000,
    method: str = "auto",
    random_state: int = 42
) -> pd.DataFrame:
    """
    Generate synthetic student profiles to handle imbalanced distributions
    (specifically underrepresented high-practical/low-academic profiles).

    Parameters:
        df (pd.DataFrame): Preprocessed features DataFrame.
        n_samples (int): Number of synthetic samples to create.
        method (str): "auto", "ctgan", "smote", or "gaussian".
        random_state (int): Deterministic seed for reproducibility.

    Returns:
        pd.DataFrame: Augmented DataFrame combining original + synthetic rows.
    """
    np.random.seed(random_state)
    logger.info(f"Generating {n_samples} synthetic student rows using method: {method}")

    numeric_df = df.select_dtypes(include=[np.number])
    if numeric_df.empty:
        logger.warning("No numeric features found for synthetic generation.")
        return df

    synthetic_rows = []

    # Attempt CTGAN if requested and library installed
    if method == "ctgan":
        try:
            from ctgan import CTGANSynthesizer  # type: ignore
            ctgan = CTGANSynthesizer(epochs=10)
            ctgan.fit(df)
            synth_df = ctgan.sample(n_samples)
            logger.info("Generated synthetic rows using CTGANSynthesizer.")
            return pd.concat([df, synth_df], ignore_index=True)
        except Exception as e:
            logger.warning(f"CTGAN generation failed ({e}), falling back to Gaussian sampling.")

    # Attempt SMOTE if target column is present
    if method == "smote" and "Burnout_Risk" in numeric_df.columns:
        try:
            from imblearn.over_sampling import SMOTE  # type: ignore
            X = numeric_df.drop(columns=["Burnout_Risk"])
            y = numeric_df["Burnout_Risk"]
            smote = SMOTE(random_state=random_state)
            X_res, y_res = smote.fit_resample(X, y)
            res_df = pd.DataFrame(X_res, columns=X.columns)
            res_df["Burnout_Risk"] = y_res
            logger.info(f"Generated synthetic rows using SMOTE. Total size: {len(res_df)}")
            return res_df
        except Exception as e:
            logger.warning(f"SMOTE generation failed ({e}), falling back to Gaussian sampling.")

    # Default / Fallback: Bootstrapped Gaussian sampling focused on Practical Gems
    import warnings
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", category=RuntimeWarning)
        means = numeric_df.mean().fillna(0.0)
        stds = numeric_df.std().fillna(1.0).replace(0, 1.0)

    # Filter high-practical profiles (SEC_Avg or Practical_Score > 75) if present
    practical_subset = numeric_df[
        (numeric_df.get("SEC_Avg", pd.Series([80]*len(numeric_df))) >= 70) |
        (numeric_df.get("Practical_Score", pd.Series([80]*len(numeric_df))) >= 70)
    ]
    source_df = practical_subset if not practical_subset.empty else numeric_df

    for _ in range(n_samples):
        sample = source_df.sample(n=1, random_state=np.random.randint(0, 100000)).values.flatten()
        noise = np.random.normal(0, 0.08, size=len(numeric_df.columns))
        synth_vals = sample + (stds.values * noise)
        synthetic_rows.append(synth_vals)

    synth_df = pd.DataFrame(synthetic_rows, columns=numeric_df.columns)

    # Non-numeric / Identity columns carry anonymized placeholder IDs
    for col in df.columns:
        if col not in synth_df.columns:
            synth_df[col] = [f"SYNTH_{i+1:04d}" for i in range(len(synth_df))]

    # 4. Post-processing & Validation on Synthetic Data
    for col in synth_df.columns:
        if pd.api.types.is_numeric_dtype(synth_df[col]):
            # Clip percentages and marks to valid [0, 100] range
            if any(k in col for k in ["Avg", "Score", "Per", "marks", "TH", "PR", "SLA", "DSC", "AEC", "SEC", "VEC", "INP"]):
                synth_df[col] = synth_df[col].clip(0, 100).round(2)
            # Ensure time budgets are non-negative
            elif any(k in col.lower() for k in ["time", "duration", "hours"]):
                synth_df[col] = synth_df[col].clip(0, 24).round(2)
            # Binary risk indicators
            elif col == "Burnout_Risk":
                synth_df[col] = (synth_df[col] >= 0.5).astype(int)

    combined_df = pd.concat([df, synth_df], ignore_index=True)
    logger.info(f"Synthetic data generation complete. Total augmented dataset size: {len(combined_df)}")
    return combined_df


def generate_schema_contract(df: pd.DataFrame, output_path: str = "data/processed/schema_contract.json") -> Dict[str, Any]:
    """
    Generate a machine-readable JSON schema description detailing feature names, data types,
    physical domain definitions, and value constraints for Developer 2's ML/DL model consumption.
    """
    schema_info = {
        "dataset_name": "SIEAS Tier 1 Unified Feature Store",
        "total_rows": len(df),
        "total_features": len(df.columns),
        "features": {}
    }

    for col in df.columns:
        dtype_str = str(df[col].dtype)
        is_numeric = pd.api.types.is_numeric_dtype(df[col])

        feat_meta = {
            "type": dtype_str,
            "nullable": bool(df[col].isnull().any()),
            "description": ""
        }

        if is_numeric:
            feat_meta["min"] = float(df[col].min()) if not df[col].empty else 0.0
            feat_meta["max"] = float(df[col].max()) if not df[col].empty else 0.0
            feat_meta["mean"] = float(df[col].mean()) if not df[col].empty else 0.0

        if col == "Study_to_Gaming_Ratio":
            feat_meta["description"] = "Ratio of daily study hours to gaming hours + 0.1 (SRS Metric)"
        elif col == "Burnout_Risk":
            feat_meta["description"] = "Binary flag (1 if Travel_time > 3 and Sleep Duration < 6, else 0)"
        elif "DSC_Avg" in col:
            feat_meta["description"] = "Discipline Specific Core (OSY, STE, DSU, etc.) average percentage [0-100]"
        elif "AEC_Avg" in col:
            feat_meta["description"] = "Ability Enhancement Course average percentage [0-100]"
        elif "SEC_Avg" in col:
            feat_meta["description"] = "Skill Enhancement Course average percentage [0-100]"
        elif "VEC_Avg" in col:
            feat_meta["description"] = "Value Education Course average percentage [0-100]"
        elif "INP_Avg" in col:
            feat_meta["description"] = "Industry Internship & Capstone Project average percentage [0-100]"
        elif col == "Practical_Score":
            feat_meta["description"] = "Combined practical competency score (SEC_Avg + INP_Avg) / 2"
        elif col == "Academic_Score":
            feat_meta["description"] = "Combined academic score (0.4*DSC_Avg + 0.3*AEC_Avg + 0.3*VEC_Avg)"
        else:
            feat_meta["description"] = f"Raw/Processed feature {col}"

        schema_info["features"][col] = feat_meta

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(schema_info, f, indent=2)

    logger.info(f"Schema contract exported to: {output_path}")
    return schema_info


def save_processed_datasets(
    df: pd.DataFrame,
    parquet_path: str = "data/processed/processed_features.parquet",
    csv_path: str = "data/processed/feature_matrix.csv"
) -> None:
    """
    Save the final unified feature store datasets to parquet and CSV formats,
    and generate the Developer 2 feature schema contract.
    """
    os.makedirs(os.path.dirname(parquet_path), exist_ok=True)
    os.makedirs(os.path.dirname(csv_path), exist_ok=True)

    # Save to Parquet
    df.to_parquet(parquet_path, index=False)
    logger.info(f"Saved processed parquet dataset to: {parquet_path}")

    # Save to CSV
    df.to_csv(csv_path, index=False)
    logger.info(f"Saved processed CSV dataset to: {csv_path}")

    # Generate schema contract JSON
    contract_path = os.path.join(os.path.dirname(parquet_path), "schema_contract.json")
    generate_schema_contract(df, contract_path)

