"""
Module: src/utils/pdf_exporter.py
Task 3.3 / FR-20: Downloadable Student PDF Report Card Generator (Developer 3)

Generates a clean PDF performance and recommendation report for any student.
"""

import io
import logging
from typing import Dict, Any

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)


def generate_student_pdf_report(student_data: Dict[str, Any]) -> bytes:
    """
    Generate downloadable PDF byte stream using fpdf2.
    """
    try:
        from fpdf import FPDF

        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Helvetica", "B", 16)
        pdf.set_text_color(30, 41, 59)
        pdf.cell(0, 10, text="AI-Driven Holistic Student Performance Card", align="C")
        pdf.ln(8)

        pdf.set_font("Helvetica", "I", 10)
        pdf.set_text_color(100, 116, 139)
        pdf.cell(0, 6, text="Official 360-Degree Evaluation & DSSI Shortlist Report", align="C")
        pdf.ln(10)

        # Student Profile Section
        pdf.set_font("Helvetica", "B", 12)
        pdf.set_text_color(15, 23, 42)
        pdf.cell(0, 7, text="Student Identification")
        pdf.ln(7)
        pdf.line(10, pdf.get_y(), 200, pdf.get_y())
        pdf.ln(4)

        pdf.set_font("Helvetica", "", 10)
        roll_id = str(student_data.get("roll_id", "N/A"))
        name = str(student_data.get("name", "Student"))
        dssi = str(student_data.get("dssi_score", "N/A"))
        tier = str(student_data.get("tier", "N/A"))

        pdf.cell(95, 6, text=f"Name: {name}")
        pdf.cell(95, 6, text=f"Roll / Identifier: {roll_id}")
        pdf.ln(6)
        pdf.cell(95, 6, text=f"DSSI Holistic Score: {dssi}/100")
        pdf.cell(95, 6, text=f"Assigned Tier: {tier}")
        pdf.ln(10)

        # Academic vs Practical Breakdown
        pdf.set_font("Helvetica", "B", 12)
        pdf.cell(0, 7, text="Course Category Performance")
        pdf.ln(7)
        pdf.line(10, pdf.get_y(), 200, pdf.get_y())
        pdf.ln(4)

        scores = student_data.get("scores", {})
        pdf.set_font("Helvetica", "", 10)
        pdf.cell(95, 6, text=f"Discipline Core (DSC): {scores.get('DSC_Avg', 'N/A')}%")
        pdf.cell(95, 6, text=f"Skill Enhancement (SEC): {scores.get('SEC_Avg', 'N/A')}%")
        pdf.ln(6)
        pdf.cell(95, 6, text=f"Ability Enhancement (AEC): {scores.get('AEC_Avg', 'N/A')}%")
        pdf.cell(95, 6, text=f"Value Education (VEC): {scores.get('VEC_Avg', 'N/A')}%")
        pdf.ln(6)
        pdf.cell(95, 6, text=f"Project Score (NLP Graded): {scores.get('Project_Score', 'N/A')}%")
        pdf.ln(10)

        # Recommendations Checklist
        pdf.set_font("Helvetica", "B", 12)
        pdf.cell(0, 7, text="Personalized Action & Intervention Plan")
        pdf.ln(7)
        pdf.line(10, pdf.get_y(), 200, pdf.get_y())
        pdf.ln(4)

        pdf.set_font("Helvetica", "", 10)
        actions = student_data.get("action_plan", [])
        if actions:
            for item in actions:
                cat = item.get("category", "General")
                act = item.get("action", "")
                prio = item.get("priority", "Medium")
                pdf.multi_cell(0, 6, text=f"[{prio} Priority] {cat}: {act}")
        else:
            pdf.cell(0, 6, text="No risk deficiencies detected. Continue high performance track.")

        return bytes(pdf.output())

    except Exception as e:
        logger.warning(f"FPDF generation fallback used: {e}")
        fallback = f"Student Performance Report - {student_data.get('name', 'Student')}\nRoll ID: {student_data.get('roll_id')}\nDSSI: {student_data.get('dssi_score')}\nTier: {student_data.get('tier')}"
        return fallback.encode("utf-8")
