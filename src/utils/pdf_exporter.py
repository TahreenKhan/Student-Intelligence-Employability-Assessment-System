"""
Module: src/utils/pdf_exporter.py
Task 3.3 / FR-20: Downloadable Student PDF Report Card Generator (Developer 3)

Generates a print-safe Cyberpunk Neon styled PDF performance and recommendation report.
"""

import io
import logging
from typing import Dict, Any

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)


import re

def _clean_pdf_text(text: Any) -> str:
    """Sanitize text for standard FPDF Helvetica font by removing emojis and non-Latin1 characters."""
    if text is None:
        return ""
    s = str(text)
    # Remove emojis and non-Latin-1 characters
    return s.encode("latin-1", "ignore").decode("latin-1").strip()


def generate_student_pdf_report(student_data: Dict[str, Any]) -> bytes:
    """
    Generate downloadable PDF byte stream using fpdf2 with Cyberpunk Neon branding.
    """
    try:
        from fpdf import FPDF

        class CyberPDF(FPDF):
            def header(self):
                # Top Dark Cyber Banner (32mm height) with Electric Cyan Accent Line
                self.set_fill_color(10, 14, 26)
                self.rect(0, 0, 210, 32, "F")
                
                self.set_draw_color(0, 240, 255)
                self.set_line_width(1.2)
                self.line(0, 32, 210, 32)
                
                self.set_y(6)
                self.set_font("Helvetica", "B", 14)
                self.set_text_color(0, 240, 255)
                self.cell(0, 7, text="SIEAS  |  STUDENT EVALUATION CARD", align="C")
                self.ln(8)
                
                self.set_font("Helvetica", "B", 8.5)
                self.set_text_color(156, 163, 175)
                self.cell(0, 5, text="HOLISTIC PERFORMANCE & DESERVING SHORTLIST REPORT", align="C")
                self.ln(12)

            def footer(self):
                self.set_y(-15)
                self.set_font("Helvetica", "I", 8)
                self.set_text_color(156, 163, 175)
                self.set_draw_color(0, 240, 255)
                self.set_line_width(0.5)
                self.line(10, 280, 200, 280)
                self.cell(0, 10, text=f"Page {self.page_no()}  |  Confidential SIEAS Evaluation Matrix", align="C")

        pdf = CyberPDF()
        pdf.add_page()
        pdf.set_auto_page_break(auto=True, margin=20)

        # 1. Student Profile & Shortlist Index Section
        pdf.set_y(38)
        pdf.set_font("Helvetica", "B", 12)
        pdf.set_text_color(10, 14, 26)
        pdf.cell(0, 7, text="1. Student Profile & Shortlist Index")
        pdf.ln(8)

        pdf.set_draw_color(0, 240, 255)
        pdf.set_line_width(0.8)
        pdf.line(10, pdf.get_y(), 200, pdf.get_y())
        pdf.ln(5)

        roll_id = _clean_pdf_text(student_data.get("roll_id", "N/A"))
        name = _clean_pdf_text(student_data.get("name", "Student"))
        batch = _clean_pdf_text(student_data.get("batch", "Batch 2024-25"))
        dssi = _clean_pdf_text(student_data.get("dssi_score", "N/A"))
        tier = _clean_pdf_text(student_data.get("tier", "N/A"))
        tier_label = _clean_pdf_text(student_data.get("tier_label", "Shortlist Status"))

        pdf.set_font("Helvetica", "", 10)
        pdf.set_text_color(30, 41, 59)
        pdf.cell(95, 6, text=f"Student Name: {name}")
        pdf.cell(95, 6, text=f"Roll / Identifier: {roll_id}")
        pdf.ln(6)
        pdf.cell(95, 6, text=f"Academic Batch: {batch}")
        pdf.cell(95, 6, text=f"Shortlist Status: {tier_label}")
        pdf.ln(9)

        # DSSI Score & Tier Badge Container
        pdf.set_font("Helvetica", "B", 13)
        pdf.set_text_color(0, 150, 200) # Print-safe Electric Cyan
        pdf.cell(95, 7, text=f"DSSI Holistic Score: {dssi} / 100")

        # Tier Badge (Clean filled pill box)
        pdf.set_font("Helvetica", "B", 9.5)
        if "1" in tier:
            pdf.set_fill_color(255, 215, 0) # Gold
            pdf.set_text_color(0, 0, 0)
        elif "2" in tier:
            pdf.set_fill_color(59, 130, 246) # Electric Blue
            pdf.set_text_color(255, 255, 255)
        elif "3" in tier:
            pdf.set_fill_color(100, 116, 139) # Slate
            pdf.set_text_color(255, 255, 255)
        else:
            pdf.set_fill_color(239, 68, 68) # Red/Coral
            pdf.set_text_color(255, 255, 255)

        # Clean tier label string to prevent duplicate closing brackets (e.g. "Practical Gem (Shortlist Alert!)")
        clean_label = tier_label.strip()
        if clean_label.startswith("Tier"):
            badge_text = _clean_pdf_text(clean_label)
        else:
            badge_text = _clean_pdf_text(f"Tier: {tier} - {clean_label}")

        pdf.cell(95, 7, text=badge_text, align="C", fill=True)
        pdf.ln(13)

        # 2. Course Category & Practical Breakdown Section
        pdf.set_font("Helvetica", "B", 12)
        pdf.set_text_color(10, 14, 26)
        pdf.cell(0, 7, text="2. Course Category & Practical Breakdown")
        pdf.ln(8)

        pdf.set_draw_color(0, 240, 255)
        pdf.set_line_width(0.8)
        pdf.line(10, pdf.get_y(), 200, pdf.get_y())
        pdf.ln(5)

        scores = student_data.get("scores", {})
        pdf.set_font("Helvetica", "", 10)
        pdf.set_text_color(30, 41, 59)
        pdf.cell(95, 6, text=f"Discipline Core (DSC): {_clean_pdf_text(scores.get('DSC_Avg', 'N/A'))}%")
        pdf.cell(95, 6, text=f"Skill Enhancement (SEC): {_clean_pdf_text(scores.get('SEC_Avg', 'N/A'))}%")
        pdf.ln(6)
        pdf.cell(95, 6, text=f"Ability Enhancement (AEC): {_clean_pdf_text(scores.get('AEC_Avg', 'N/A'))}%")
        pdf.cell(95, 6, text=f"Value Education (VEC): {_clean_pdf_text(scores.get('VEC_Avg', 'N/A'))}%")
        pdf.ln(6)
        pdf.cell(95, 6, text=f"Project Score (Hugging Face MiniLM): {_clean_pdf_text(scores.get('Project_Score', 'N/A'))}%")
        pdf.cell(95, 6, text=f"Internship Score: {_clean_pdf_text(student_data.get('intern_score', 'N/A'))}%")
        pdf.ln(11)

        # 3. Actionable Remedial Intervention Checklist Section
        pdf.set_font("Helvetica", "B", 12)
        pdf.set_text_color(10, 14, 26)
        pdf.cell(0, 7, text="3. Personalized Action & Remedial Intervention Plan")
        pdf.ln(8)

        pdf.set_draw_color(0, 240, 255)
        pdf.set_line_width(0.8)
        pdf.line(10, pdf.get_y(), 200, pdf.get_y())
        pdf.ln(5)

        actions = student_data.get("action_plan", [])
        if actions:
            pdf.set_font("Helvetica", "", 9.5)
            for item in actions:
                cat = _clean_pdf_text(item.get("category", "General"))
                act = _clean_pdf_text(item.get("action", ""))
                prio = _clean_pdf_text(item.get("priority", "Medium"))

                if prio.upper() == "HIGH":
                    pdf.set_text_color(180, 0, 0)
                elif prio.upper() == "MEDIUM":
                    pdf.set_text_color(160, 110, 0)
                else:
                    pdf.set_text_color(0, 120, 0)

                pdf.cell(28, 6, text=f"[{prio}]")
                pdf.set_text_color(30, 41, 59)
                pdf.multi_cell(162, 6, text=f"{cat}: {act}")
                pdf.ln(1)
        else:
            pdf.set_font("Helvetica", "I", 10)
            pdf.cell(0, 6, text="No risk deficiencies detected. Continue high performance track.")

        return bytes(pdf.output())

    except Exception as e:
        logger.warning(f"FPDF generation fallback used: {e}")
        fallback = f"Student Performance Report - {student_data.get('name', 'Student')}\nRoll ID: {student_data.get('roll_id')}\nDSSI: {student_data.get('dssi_score')}\nTier: {student_data.get('tier')}"
        return fallback.encode("utf-8")
