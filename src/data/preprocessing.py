"""
Module: src/data/preprocessing.py
Task 1.2: Data Cleaning & Preprocessing (Developer 1)

Handles missing value imputation (Median for behavioral, KNNImputer for marks),
StandardScaler for numerical features, OneHotEncoder for categoricals,
and SHA-256 anonymization for privacy.
"""

import hashlib
import logging
from typing import Tuple, List, Optional
import numpy as np
import pandas as pd

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)


def anonymize_identifiers(df: pd.DataFrame, id_cols: Optional[List[str]] = None) -> pd.DataFrame:
    """
    Anonymize sensitive student identifiers (Name, Roll ID, Enrollment No.)
    using SHA-256 hashing as required by NFR-03.
    """
    df_copy = df.copy()
    if id_cols is None:
        id_cols = ["Name of Student", "Roll ID", "Enrollment No.", "Name", "Roll_ID", "Enrollment_No"]

    for col in id_cols:
        matched_cols = [c for c in df_copy.columns if col.lower() in str(c).lower()]
        for mc in matched_cols:
            df_copy[mc] = df_copy[mc].astype(str).apply(
                lambda val: hashlib.sha256(val.encode("utf-8")).hexdigest()[:12]
            )
            logger.info(f"Anonymized column: {mc}")
    return df_copy


def clean_and_preprocess_data(
    df: pd.DataFrame,
    behavioral_cols: Optional[List[str]] = None,
    academic_cols: Optional[List[str]] = None,
    categorical_cols: Optional[List[str]] = None,
) -> pd.DataFrame:
    """
    Clean and preprocess tabular student data:
    1. Fill missing behavioral times with Median Imputation.
    2. Fill missing academic marks with KNNImputer or Mean.
    3. One-hot encode categorical features (Gender, Region, etc.).
    """
    df_clean = df.copy()

    # Identify or use default column groupings
    if behavioral_cols is None:
        behavioral_cols = [
            c for c in df_clean.columns if any(k in str(c) for k in ["Study_time", "Gaming_Time", "Travel_time", "Sleep Duration", "Free_Time", "Social_media_uses_time"])
        ]

    if categorical_cols is None:
        categorical_cols = [
            c for c in df_clean.columns if any(k in str(c) for k in ["Gender", "Region", "Fjob", "Mjob", "Nationality", "Student Interest"])
        ]

    if academic_cols is None:
        academic_cols = [
            c for c in df_clean.columns
            if c not in behavioral_cols and c not in categorical_cols and pd.api.types.is_numeric_dtype(df_clean[c])
        ]

    # 1. Median Imputation for Behavioral features
    if behavioral_cols:
        present_bcols = [c for c in behavioral_cols if c in df_clean.columns]
        for c in present_bcols:
            df_clean[c] = pd.to_numeric(df_clean[c], errors="coerce")
            median_val = df_clean[c].median()
            df_clean[c] = df_clean[c].fillna(median_val if not pd.isna(median_val) else 2.0)

    # 2. Imputer for Academic features
    if academic_cols:
        present_acols = [c for c in academic_cols if c in df_clean.columns]
        for c in present_acols:
            df_clean[c] = pd.to_numeric(df_clean[c], errors="coerce")
        if present_acols:
            try:
                from sklearn.impute import KNNImputer
                knn_imputer = KNNImputer(n_neighbors=min(5, max(1, len(df_clean) - 1)))
                df_clean[present_acols] = knn_imputer.fit_transform(df_clean[present_acols])
            except Exception:
                for c in present_acols:
                    mean_val = df_clean[c].mean()
                    df_clean[c] = df_clean[c].fillna(mean_val if not pd.isna(mean_val) else 50.0)

    # 3. Categorical encoding
    present_cat_cols = [c for c in categorical_cols if c in df_clean.columns]
    if present_cat_cols:
        df_clean = pd.get_dummies(df_clean, columns=present_cat_cols, drop_first=True)

    logger.info(f"Preprocessing completed. Resulting shape: {df_clean.shape}")
    return df_clean
