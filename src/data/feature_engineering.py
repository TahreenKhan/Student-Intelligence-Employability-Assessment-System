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
    - DSC_Avg (Discipline Specific Core: OSY, STE, DSU, DMS, DCC, MIC, BSC, CGR, etc.)
    - AEC_Avg (Ability Enhancement: AMS, BEE, PIC, JPR, BMS, ENG, ENDS, SPI, CLS, etc.)
    - SEC_Avg (Skill Enhancement: WPD, OOP, UID, PWP, PCO, WPC, ICT, etc.)
    - VEC_Avg (Value Education: EES, YAM, SFS, EIC, etc.)
    - INP_Avg (Industry Internship / Project: IPR, Capstone, Internship, Project)
    """
    df_out = df.copy()

    categories = {
        "DSC_Avg": ["DSC", "OSY", "STE", "DSU", "DMS", "DCC", "MIC", "BSC", "CGR", "BLP", "DTE", "EGP"],
        "AEC_Avg": ["AEC", "AMS", "BEE", "PIC", "JPR", "BMS", "ENG", "ENDS", "SPI", "CLS"],
        "SEC_Avg": ["SEC", "WPD", "OOP", "UID", "PWP", "PCO", "WPC", "ICT"],
        "VEC_Avg": ["VEC", "EES", "YAM", "SFS", "EIC"],
        "INP_Avg": ["INP", "IPR", "Capstone", "Internship", "Project_Score", "Project"],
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
            df_out[cat_name] = pct_cols.mean(axis=1).round(2).fillna(65.0)
            logger.info(f"Calculated {cat_name} from {len(matched_cols)} matching subject columns.")
        else:
            if cat_name not in df_out.columns:
                df_out[cat_name] = 65.0

    return df_out


def compute_engineered_features(df: pd.DataFrame) -> pd.DataFrame:
    """
    Calculates SRS behavioral & cognitive risk indicators and practical/academic summary metrics:
    - Study_to_Gaming_Ratio = Study_time / (Gaming_Time + 0.1)
    - Burnout_Risk = 1 if (Travel_time > 3 and Sleep Duration < 6) else 0
    - Course taxonomy averages (DSC_Avg, AEC_Avg, SEC_Avg, VEC_Avg, INP_Avg)
    - Practical_Score = (SEC_Avg + INP_Avg) / 2
    - Academic_Score = 0.4*DSC_Avg + 0.3*AEC_Avg + 0.3*VEC_Avg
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
    df_fe["Practical_Score"] = ((df_fe["SEC_Avg"] + df_fe["INP_Avg"]) / 2.0).round(2)
    df_fe["Academic_Score"] = (
        0.4 * df_fe["DSC_Avg"] + 0.3 * df_fe["AEC_Avg"] + 0.3 * df_fe["VEC_Avg"]
    ).round(2)

    logger.info("Feature engineering, course taxonomy aggregation, and ratio calculations complete.")
    return df_fe

