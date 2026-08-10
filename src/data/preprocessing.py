"""
Module: src/data/preprocessing.py
Task 1.2: Data Cleaning & Preprocessing (Developer 1)

Handles missing value imputation (Median for behavioral time budgets, KNNImputer for marks),
StandardScaler for numerical features, OneHotEncoder for categoricals,
and SHA-256 anonymization for student privacy compliance (NFR-03).
"""

import hashlib
import logging
from typing import Tuple, List, Optional, Union
import numpy as np
import pandas as pd
from sklearn.impute import SimpleImputer, KNNImputer
from sklearn.preprocessing import StandardScaler

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)


def anonymize_identifiers(df: pd.DataFrame, id_cols: Optional[List[str]] = None) -> pd.DataFrame:
    """
    Anonymize sensitive student identifiers (Name, Roll ID, Enrollment No.)
    using SHA-256 hashing as required by NFR-03.
    """
    df_copy = df.copy()
    if id_cols is None:
        id_cols = [
            "Name of Student", "Roll ID", "Enrollment No.",
            "Name", "Roll_ID", "Enrollment_No", "Student_Name"
        ]

    for col in id_cols:
        matched_cols = [c for c in df_copy.columns if col.lower() in str(c).lower()]
        for mc in matched_cols:
            df_copy[mc] = df_copy[mc].astype(str).apply(
                lambda val: hashlib.sha256(val.encode("utf-8")).hexdigest()[:12] if val and val != "nan" else "ANON_ID"
            )
            logger.info(f"Anonymized identifier column: {mc}")
    return df_copy


def clean_and_preprocess_data(
    df: pd.DataFrame,
    behavioral_cols: Optional[List[str]] = None,
    academic_cols: Optional[List[str]] = None,
    categorical_cols: Optional[List[str]] = None,
    anonymize: bool = True
) -> pd.DataFrame:
    """
    Clean and preprocess tabular student data:
    1. Anonymize student identity columns (SHA-256).
    2. Fill missing behavioral times with Median Imputation.
    3. Fill missing academic marks with KNNImputer (k=5).
    4. One-hot encode categorical features (Gender, Region, Jobs, etc.).
    """
    df_clean = df.copy()

    # 1. Anonymization
    if anonymize:
        df_clean = anonymize_identifiers(df_clean)

    # Automatically identify column groupings if not explicitly provided
    if behavioral_cols is None:
        behavioral_keywords = [
            "study_time", "gaming_time", "travel_time",
            "sleep duration", "free_time", "social_media_uses_time"
        ]
        behavioral_cols = [
            c for c in df_clean.columns
            if any(k in str(c).lower() for k in behavioral_keywords)
        ]

    if categorical_cols is None:
        cat_keywords = [
            "gender", "region", "fjob", "mjob", "nationality", "student interest"
        ]
        identity_cols = {
            "name of student", "roll id", "enrollment no.", "enrollment no",
            "name", "roll_id", "enrollment_no", "student_name", "batch"
        }
        categorical_cols = [
            c for c in df_clean.columns
            if (any(k in str(c).lower() for k in cat_keywords) or df_clean[c].dtype == "object")
            and str(c).strip().lower() not in identity_cols
        ]

    if academic_cols is None:
        non_academic_cols = set(behavioral_cols + categorical_cols + [
            "Batch", "Roll ID", "Enrollment No.", "Name of Student",
            "Name", "Roll_ID", "Enrollment_No"
        ])
        academic_cols = [
            c for c in df_clean.columns
            if c not in non_academic_cols and pd.api.types.is_numeric_dtype(df_clean[c])
        ]

    # 2. Median Imputation for Behavioral features
    present_bcols = [c for c in behavioral_cols if c in df_clean.columns]
    if present_bcols:
        import warnings
        for c in present_bcols:
            df_clean[c] = pd.to_numeric(df_clean[c], errors="coerce")
            with warnings.catch_warnings():
                warnings.simplefilter("ignore", category=RuntimeWarning)
                med = df_clean[c].median()
            default_val = 7.0 if "sleep" in c.lower() else (2.0 if "study" in c.lower() else 1.0)
            fill_val = med if not pd.isna(med) else default_val
            df_clean[c] = df_clean[c].fillna(fill_val)
        logger.info(f"Median imputation applied to behavioral columns: {present_bcols}")

    # 3. KNN Imputation for Academic features (k=5)
    present_acols = [c for c in academic_cols if c in df_clean.columns]
    if present_acols:
        for c in present_acols:
            df_clean[c] = pd.to_numeric(df_clean[c], errors="coerce")
            # Pre-fill all-NaN columns with default 65.0 so KNN imputer keeps full column length
            if df_clean[c].isnull().all():
                df_clean[c] = df_clean[c].fillna(65.0)

        n_neighbors = min(5, max(1, len(df_clean) - 1))
        try:
            knn_imputer = KNNImputer(n_neighbors=n_neighbors)
            df_clean[present_acols] = knn_imputer.fit_transform(df_clean[present_acols])
            logger.info(f"KNN imputation (k={n_neighbors}) applied to academic mark columns.")
        except Exception as e:
            logger.warning(f"KNN Imputer fallback triggered ({e}). Using median imputation for marks.")
            import warnings
            for c in present_acols:
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore", category=RuntimeWarning)
                    m_val = df_clean[c].median()
                df_clean[c] = df_clean[c].fillna(m_val if not pd.isna(m_val) else 65.0)


    # 4. Categorical One-Hot Encoding
    present_cat_cols = [
        c for c in categorical_cols
        if c in df_clean.columns and c not in ["Roll ID", "Enrollment No.", "Name of Student"]
    ]
    if present_cat_cols:
        df_clean = pd.get_dummies(df_clean, columns=present_cat_cols, drop_first=True, dtype=int)
        logger.info(f"One-hot encoded categorical columns: {present_cat_cols}")

    logger.info(f"Preprocessing completed successfully. Preprocessed shape: {df_clean.shape}")
    return df_clean


def scale_numerical_features(
    df: pd.DataFrame,
    exclude_cols: Optional[List[str]] = None,
    scaler: Optional[StandardScaler] = None
) -> Tuple[pd.DataFrame, StandardScaler]:
    """
    Scale numerical features using StandardScaler while excluding identity & target columns.

    Parameters:
        df (pd.DataFrame): DataFrame containing numerical features.
        exclude_cols (Optional[List[str]]): List of columns to exclude from scaling.
        scaler (Optional[StandardScaler]): Pre-fitted StandardScaler instance.

    Returns:
        Tuple[pd.DataFrame, StandardScaler]: (Scaled DataFrame, Fitted StandardScaler instance)
    """
    df_scaled = df.copy()
    if exclude_cols is None:
        exclude_cols = ["Roll ID", "Enrollment No.", "Name of Student", "Batch", "Burnout_Risk"]

    numeric_cols = [
        c for c in df_scaled.select_dtypes(include=[np.number]).columns
        if c not in exclude_cols
    ]

    if not numeric_cols:
        return df_scaled, scaler or StandardScaler()

    if scaler is None:
        scaler = StandardScaler()
        df_scaled[numeric_cols] = scaler.fit_transform(df_scaled[numeric_cols])
    else:
        df_scaled[numeric_cols] = scaler.transform(df_scaled[numeric_cols])

    return df_scaled, scaler

