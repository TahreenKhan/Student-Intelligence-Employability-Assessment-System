"""
Module: src/data/ingestion.py
Task 1.1: Multi-Format Data Ingestion (Developer 1)

Handles loading structured data (.xlsx with multi-level headers, .csv, .json)
and unstructured data (PDF resumes).
"""

import os
import json
import logging
from typing import Union, Dict, Any, List, Optional
import pandas as pd

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)


def flatten_multiindex_columns(df: pd.DataFrame) -> pd.DataFrame:
    """
    Flatten MultiIndex columns into clean single strings if multi-header Excel was loaded.
    """
    if isinstance(df.columns, pd.MultiIndex):
        new_cols = []
        for col_tuple in df.columns.values:
            valid_parts = [
                str(c).strip() for c in col_tuple
                if str(c).strip() and not str(c).startswith("Unnamed") and not str(c).startswith("level_")
            ]
            new_cols.append("_".join(valid_parts) if valid_parts else str(col_tuple[-1]))
        df.columns = new_cols
    return df


def load_student_data(file_path: str, header_levels: Union[int, List[int]] = [0, 1, 2, 3]) -> pd.DataFrame:
    """
    Load student dataset from Excel (.xlsx), CSV (.csv), or JSON (.json).

    Parameters:
        file_path (str): Absolute or relative path to the dataset file.
        header_levels (Union[int, List[int]]): Header levels to parse for Excel files.

    Returns:
        pd.DataFrame: Loaded student dataset DataFrame with flattened column names.
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Data file not found at: {file_path}")

    ext = os.path.splitext(file_path)[-1].lower()
    logger.info(f"Loading student data from: {file_path} (Format: {ext})")

    if ext in [".xlsx", ".xls"]:
        try:
            # Try multi-level header first as specified in SRS for Docs/data (1).xlsx
            df = pd.read_excel(file_path, header=header_levels)
            df = flatten_multiindex_columns(df)
        except Exception:
            logger.warning("Multi-header read failed, falling back to default single header.")
            df = pd.read_excel(file_path)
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
        import pypdf
        reader = pypdf.PdfReader(pdf_path)
        for page in reader.pages:
            text = page.extract_text()
            if text:
                text_content.append(text)
    except Exception as e:
        logger.warning(f"Error reading PDF with pypdf: {e}. Attempting basic fallback.")
        try:
            import pdfplumber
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
    Validate that required 113 columns or essential demographic/academic columns exist.
    """
    if expected_columns is None:
        expected_columns = [
            "Study_time",
            "Gaming_Time",
            "Travel_time",
            "Sleep Duration",
        ]

    flattened_cols = [str(col).strip() for col in df.columns]
    missing = [col for col in expected_columns if not any(col.lower() in fc.lower() for fc in flattened_cols)]

    if missing:
        logger.warning(f"Schema check warning: Missing essential columns: {missing}")
        return False
    return True
