"""
Module: src/data/feature_engineering.py
Task 1.3: Feature Engineering & Ratios (Developer 1)

Implements domain-specific educational ratios, burnout risk scoring,
and Course Category averages (DSC, AEC, SEC, VEC, INP) normalized to percentage scale [0, 100].
"""

import logging
import re
from typing import Dict, List, Optional
import pandas as pd
import numpy as np

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)


def normalize_column_to_percentage(series: pd.Series, col_name: str) -> pd.Series:
    """
    Normalize subject marks to percentage [0, 100] scale based on column max marks suffix
    (e.g., _50, _75, _25, _200).
    """
    s_numeric = pd.to_numeric(series, errors="coerce")
    match = re.search(r"_(\d+)$", str(col_name).strip())
    if match:
        max_marks = float(match.group(1))
        if max_marks > 0 and max_marks != 100:
            return (s_numeric / max_marks) * 100.0
    return s_numeric


def compute_course_category_averages(df: pd.DataFrame) -> pd.DataFrame:
    """
    Computes aggregated percentage performance across 5 SRS course categories:
    - DSC_Avg_Core (Discipline Specific Core: OSY, STE, DSU, DMS, DCC, MIC, BSC, CGR, etc.)
    - AEC_Avg_Ability (Ability Enhancement: AMS, BEE, PIC, JPR, BMS, ENG, ENDS, SPI, CLS, etc.)
    - SEC_Avg_Practical (Skill Enhancement: WPD, OOP, UID, PWP, PCO, WPC, ICT, etc.)
    - VEC_Avg_Values (Value Education: EES, YAM, SFS, EIC, etc.)
    - INP_Avg_Internship (Industry Internship / Project: IPR, Capstone, Internship, Project)
    """
    df_out = df.copy()

    categories = {
        "DSC_Avg_Core": ["DSC", "OSY", "STE", "DSU", "DMS", "DCC", "MIC", "BSC", "CGR", "BLP", "DTE", "EGP"],
        "AEC_Avg_Ability": ["AEC", "AMS", "BEE", "PIC", "JPR", "BMS", "ENG", "ENDS", "SPI", "CLS"],
        "SEC_Avg_Practical": ["SEC", "WPD", "OOP", "UID", "PWP", "PCO", "WPC", "ICT"],
        "VEC_Avg_Values": ["VEC", "EES", "YAM", "SFS", "EIC"],
        "INP_Avg_Internship": ["INP", "IPR", "Capstone", "Internship", "Project_Score", "Project"],
    }

    for cat_name, keywords in categories.items():
        matched_cols = [
            col for col in df_out.columns
            if any(kw.lower() in str(col).lower() for kw in keywords) and col not in categories
        ]

        if matched_cols:
            pct_cols = pd.DataFrame()
            for col in matched_cols:
                pct_cols[col] = normalize_column_to_percentage(df_out[col], col)
            import warnings
            with warnings.catch_warnings():
                warnings.simplefilter("ignore", category=RuntimeWarning)
                df_out[cat_name] = pct_cols.mean(axis=1).round(2).fillna(65.0)
            logger.info(f"Calculated {cat_name} from {len(matched_cols)} matching subject columns.")
        else:
            if cat_name not in df_out.columns:
                df_out[cat_name] = 65.0

    # Also maintain legacy aliases for backward compatibility
    df_out["DSC_Avg"] = df_out["DSC_Avg_Core"]
    df_out["AEC_Avg"] = df_out["AEC_Avg_Ability"]
    df_out["SEC_Avg"] = df_out["SEC_Avg_Practical"]
    df_out["VEC_Avg"] = df_out["VEC_Avg_Values"]
    df_out["INP_Avg"] = df_out["INP_Avg_Internship"]

    return df_out


def compute_engineered_features(df: pd.DataFrame) -> pd.DataFrame:
    """
    Calculates SRS behavioral & cognitive risk indicators, practical/academic summary metrics,
    and official supervised targets (DSSI_Score & Target_Tier & Academic_Risk_Label):
    - Study_to_Gaming_Ratio = Study_time / (Gaming_Time + 0.1)
    - Burnout_Risk = 1 if (Travel_time > 3 and Sleep Duration < 6) else 0
    - Course taxonomy averages (DSC_Avg_Core, AEC_Avg_Ability, SEC_Avg_Practical, VEC_Avg_Values, INP_Avg_Internship)
    - Practical_Score = (SEC_Avg_Practical + INP_Avg_Internship) / 2
    - Academic_Score = 0.4*DSC_Avg_Core + 0.3*AEC_Avg_Ability + 0.3*VEC_Avg_Values
    - DSSI_Score = 0.35*Academic_Score + 0.35*Practical_Score + 0.15*INP_Avg_Internship + 0.15*VEC_Avg_Values
    - Target_Tier = 0 (Tier-1), 1 (Tier-2), 2 (Tier-3), 3 (Tier-4)
    - Academic_Risk_Label = 1 (At-Risk < 70%), 0 (Low Risk >= 70%)
    """
    df_fe = df.copy()

    # 1. Study to Gaming Ratio
    study_cols = [c for c in df_fe.columns if "study_time" in str(c).lower()]
    gaming_cols = [c for c in df_fe.columns if "gaming_time" in str(c).lower()]

    if study_cols and gaming_cols:
        study = pd.to_numeric(df_fe[study_cols[0]], errors="coerce").fillna(2.0)
        gaming = pd.to_numeric(df_fe[gaming_cols[0]], errors="coerce").fillna(1.0)
        df_fe["Study_to_Gaming_Ratio"] = (study / (gaming + 0.1)).round(3)
    else:
        df_fe["Study_to_Gaming_Ratio"] = 1.0

    # 2. Burnout Risk Indicator
    travel_cols = [c for c in df_fe.columns if "travel_time" in str(c).lower()]
    sleep_cols = [c for c in df_fe.columns if "sleep" in str(c).lower()]

    if travel_cols and sleep_cols:
        travel = pd.to_numeric(df_fe[travel_cols[0]], errors="coerce").fillna(1.0)
        sleep = pd.to_numeric(df_fe[sleep_cols[0]], errors="coerce").fillna(7.0)
        df_fe["Burnout_Risk"] = ((travel > 3.0) & (sleep < 6.0)).astype(int)
    else:
        df_fe["Burnout_Risk"] = 0

    # 3. Course Taxonomy Averages
    df_fe = compute_course_category_averages(df_fe)

    # 4. Composite Practical & Academic Summary Scores
    df_fe["Practical_Score"] = ((df_fe["SEC_Avg_Practical"] + df_fe["INP_Avg_Internship"]) / 2.0).round(2)
    df_fe["Academic_Score"] = (
        0.4 * df_fe["DSC_Avg_Core"] + 0.3 * df_fe["AEC_Avg_Ability"] + 0.3 * df_fe["VEC_Avg_Values"]
    ).round(2)

    # 5. Derive Official Supervised Targets (DSSI_Score, Target_Tier, and Academic_Risk_Label)
    extra_component = df_fe.get("Extra_Score", (df_fe["SEC_Avg_Practical"] * 0.5 + df_fe["VEC_Avg_Values"] * 0.5))
    df_fe["DSSI_Score"] = (
        0.35 * df_fe["Academic_Score"] +
        0.35 * df_fe["Practical_Score"] +
        0.15 * df_fe["INP_Avg_Internship"] +
        0.15 * extra_component
    ).round(2)

    # Genuine non-leaked ML classification target: Academic_Risk_Label (1: At-Risk < 70%, 0: Low Risk >= 70%)
    df_fe["Academic_Risk_Label"] = (df_fe["Academic_Score"] < 70.0).astype(int)

    # Define Tier allocation mapping (0: Tier-1, 1: Tier-2, 2: Tier-3, 3: Tier-4)
    conditions = [
        (df_fe["Practical_Score"] >= 75.0) & (df_fe["Academic_Score"] >= 75.0), # 0: Tier-1 Deserving Star
        (df_fe["Practical_Score"] >= 70.0) & (df_fe["Academic_Score"] < 75.0),  # 1: Tier-2 Practical Gem
        (df_fe["Academic_Score"] >= 75.0)                                      # 2: Tier-3 Consistent Academic
    ]
    choices = [0, 1, 2]
    df_fe["Target_Tier"] = np.select(conditions, choices, default=3).astype(int)

    logger.info("Feature engineering, course taxonomy aggregation, and target derivation complete.")
    return df_fe
