"""
Module: src/data/feature_engineering.py
Task 1.3: Feature Engineering & Ratios (Developer 1)

Implements domain-specific educational ratios, burnout risk scoring,
and Course Category averages (DSC, AEC, SEC, VEC, INP).
"""

import logging
from typing import Dict, List, Optional
import pandas as pd
import numpy as np

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)


def compute_course_category_averages(df: pd.DataFrame) -> pd.DataFrame:
    """
    Computes aggregated performance across 5 course categories:
    - DSC_Avg (Discipline Specific Core)
    - AEC_Avg (Ability Enhancement)
    - SEC_Avg (Skill Enhancement)
    - VEC_Avg (Value Education)
    - INP_Avg (Industry Internship / Project)
    """
    df_out = df.copy()

    # Map column groups by keywords
    categories = {
        "DSC_Avg": ["DSC", "OSY", "STE", "DSU", "DMS", "Core", "Theory"],
        "AEC_Avg": ["AEC", "AMS", "BEE", "PIC", "JPR", "Math", "Aptitude"],
        "SEC_Avg": ["SEC", "WPD", "OOP", "UID", "Skill", "Practical"],
        "VEC_Avg": ["VEC", "EES", "YAM", "SFS", "Ethics", "Value"],
        "INP_Avg": ["INP", "IPR", "Capstone", "Internship", "Project_Score", "Project"],
    }

    for cat_name, keywords in categories.items():
        matched_cols = [
            col for col in df_out.columns
            if any(kw.lower() in str(col).lower() for kw in keywords) and col != cat_name
        ]
        if matched_cols:
            # Ensure numeric conversion
            numeric_subset = df_out[matched_cols].apply(pd.to_numeric, errors="coerce")
            df_out[cat_name] = numeric_subset.mean(axis=1).fillna(60.0)
        else:
            if cat_name not in df_out.columns:
                df_out[cat_name] = 60.0

    return df_out


def compute_engineered_features(df: pd.DataFrame) -> pd.DataFrame:
    """
    Calculates behavioral & cognitive risk indicators:
    - Study_to_Gaming_Ratio = Study_time / (Gaming_Time + 0.1)
    - Burnout_Risk = 1 if (Travel_time > 3 and Sleep Duration < 6) else 0
    - Course taxonomy averages (DSC_Avg, AEC_Avg, SEC_Avg, VEC_Avg, INP_Avg)
    """
    df_fe = df.copy()

    # Locate study & gaming columns
    study_cols = [c for c in df_fe.columns if "study_time" in str(c).lower()]
    gaming_cols = [c for c in df_fe.columns if "gaming_time" in str(c).lower()]

    if study_cols and gaming_cols:
        study = pd.to_numeric(df_fe[study_cols[0]], errors="coerce").fillna(2.0)
        gaming = pd.to_numeric(df_fe[gaming_cols[0]], errors="coerce").fillna(1.0)
        df_fe["Study_to_Gaming_Ratio"] = (study / (gaming + 0.1)).round(3)
    else:
        df_fe["Study_to_Gaming_Ratio"] = 1.0

    # Locate travel & sleep columns
    travel_cols = [c for c in df_fe.columns if "travel_time" in str(c).lower()]
    sleep_cols = [c for c in df_fe.columns if "sleep" in str(c).lower()]

    if travel_cols and sleep_cols:
        travel = pd.to_numeric(df_fe[travel_cols[0]], errors="coerce").fillna(1.0)
        sleep = pd.to_numeric(df_fe[sleep_cols[0]], errors="coerce").fillna(7.0)
        df_fe["Burnout_Risk"] = ((travel > 3.0) & (sleep < 6.0)).astype(int)
    else:
        df_fe["Burnout_Risk"] = 0

    # Calculate course taxonomy averages
    df_fe = compute_course_category_averages(df_fe)

    logger.info("Feature engineering and ratio calculation complete.")
    return df_fe
