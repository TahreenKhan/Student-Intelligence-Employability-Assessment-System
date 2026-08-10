"""
Module: src/data/ingestion.py
Task 1.1: Multi-Format Data Ingestion (Developer 1)

Handles loading structured student datasets (.xlsx with multi-level headers, .csv, .json)
and unstructured practical data (PDF resumes). Includes robust column normalization
and schema validation.
"""

import os
import json
import logging
from typing import Union, Dict, Any, List, Optional
import pandas as pd

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)


STANDARD_COLUMN_MAPPINGS = {
    "name of student": "Name of Student",
    "roll id": "Roll ID",
    "enrollment no.": "Enrollment No.",
    "enrollment no": "Enrollment No.",
    "batch": "Batch",
    "gender": "Gender",
    "age": "Age",
    "region": "Region",
    "nationality": "Nationality",
    "ssc_per": "SSC_Per",
    "hsc_per": "HSC_Per",
    "fjob": "Fjob",
    "mjob": "Mjob",
    "family_size": "Family_size",
    "study_time": "Study_time",
    "social_media_uses_time": "Social_media_uses_time",
    "gaming_time": "Gaming_Time",
    "travel_time": "Travel_time",
    "other_activities": "Other_Activities",
    "free_time": "Free_Time",
    "sleep duration": "Sleep Duration",
    "avilability of resources": "Availability of Resources",
    "availability of resources": "Availability of Resources",
    "student interest": "Student Interest",
}


def flatten_multiindex_columns(df: pd.DataFrame) -> pd.DataFrame:
    """
    Flatten MultiIndex columns into clean strings and standardize column names.
    Handles 4-level header Excel format from SRS data (1).xlsx.
    """
    if isinstance(df.columns, pd.MultiIndex):
        new_cols = []
        for col_tuple in df.columns.values:
            valid_parts = [
                str(c).strip() for c in col_tuple
                if str(c).strip() and not str(c).startswith("Unnamed") and not str(c).startswith("level_")
            ]
            if not valid_parts:
                new_cols.append(str(col_tuple[-1]).strip())
            elif len(valid_parts) == 1:
                new_cols.append(valid_parts[0])
            else:
                # If last part is an identity / demographic attribute name (e.g. Roll ID, Study_time)
                last_part_clean = valid_parts[-1].strip().lower()
                if last_part_clean in STANDARD_COLUMN_MAPPINGS:
                    new_cols.append(STANDARD_COLUMN_MAPPINGS[last_part_clean])
                else:
                    new_cols.append("_".join(valid_parts))
        df.columns = new_cols

    # Standardize column aliases if prefixed (e.g. Academic Data_Study_time -> Study_time)
    alias_map = {}
    for col in df.columns:
        col_str = str(col).strip()
        for key, std_name in STANDARD_COLUMN_MAPPINGS.items():
            if std_name not in df.columns and col_str.lower().endswith(key):
                alias_map[col] = std_name
                break
    if alias_map:
        df = df.rename(columns=alias_map)

    return df


def load_student_data(file_path: str, header_levels: Union[int, List[int]] = [0, 1, 2, 3]) -> pd.DataFrame:
    """
    Load student dataset from Excel (.xlsx/.xls), CSV (.csv), or JSON (.json).

    Parameters:
        file_path (str): Absolute or relative path to the dataset file.
        header_levels (Union[int, List[int]]): Header levels to parse for Excel files.

    Returns:
        pd.DataFrame: Loaded student dataset DataFrame with normalized column names.
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Data file not found at: {file_path}")

    ext = os.path.splitext(file_path)[-1].lower()
    logger.info(f"Loading student data from: {file_path} (Format: {ext})")

    if ext in [".xlsx", ".xls"]:
        try:
            df = pd.read_excel(file_path, header=header_levels)
            df = flatten_multiindex_columns(df)
        except Exception as e:
            logger.warning(f"Multi-header read failed ({e}), falling back to single header read.")
            df = pd.read_excel(file_path, header=0)
    elif ext == ".csv":
        df = pd.read_csv(file_path)
    elif ext == ".json":
        df = pd.read_json(file_path)
    else:
        raise ValueError(f"Unsupported file format '{ext}'. Expected .xlsx, .csv, or .json")

    logger.info(f"Successfully loaded dataset with shape: {df.shape}")
    return df


def extract_pdf_resume_text(pdf_path: str) -> str:
    """
    Extract raw text content from a student resume PDF.

    Parameters:
        pdf_path (str): Path to the resume PDF file.

    Returns:
        str: Extracted textual content.
    """
    if not os.path.exists(pdf_path):
        raise FileNotFoundError(f"PDF file not found at: {pdf_path}")

    text_content = []
    try:
        import pypdf  # type: ignore
        reader = pypdf.PdfReader(pdf_path)
        for page in reader.pages:
            text = page.extract_text()
            if text:
                text_content.append(text)
    except Exception as e:
        logger.warning(f"Error reading PDF with pypdf: {e}. Attempting basic fallback with pdfplumber.")
        try:
            import pdfplumber  # type: ignore
            with pdfplumber.open(pdf_path) as pdf:
                for page in pdf.pages:
                    text = page.extract_text()
                    if text:
                        text_content.append(text)
        except Exception as err:
            logger.error(f"Failed to extract text from PDF: {err}")
            return ""

    return "\n".join(text_content)


def validate_schema(df: pd.DataFrame, expected_columns: Optional[List[str]] = None) -> bool:
    """
    Validate that essential student data columns are present in the DataFrame.

    Parameters:
        df (pd.DataFrame): DataFrame to check.
        expected_columns (Optional[List[str]]): List of required column names.

    Returns:
        bool: True if validation passes, False otherwise.
    """
    if expected_columns is None:
        expected_columns = [
            "Study_time",
            "Gaming_Time",
            "Travel_time",
            "Sleep Duration",
        ]

    flattened_cols = [str(col).strip().lower() for col in df.columns]
    missing = []
    for col in expected_columns:
        target = col.strip().lower()
        if not any(target in fc for fc in flattened_cols):
            missing.append(col)

    if missing:
        logger.warning(f"Schema check warning: Missing essential columns: {missing}")
        return False

    logger.info("Schema validation passed successfully.")
    return True

