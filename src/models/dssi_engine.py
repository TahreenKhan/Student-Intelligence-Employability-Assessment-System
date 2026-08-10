"""
Module: src/models/dssi_engine.py
Task 2.3: DSSI (Deserving Student Shortlist Index) Calculator Engine (Developer 2)

Formula:
S_DSSI = 0.35 * S_acad + 0.35 * S_proj + 0.15 * S_intern + 0.15 * S_extra

Tiers:
- Tier-1: Deserving Star Talent (High Practical + High Academic)
- Tier-2: Practical Gem (Shortlist Alert!) (High Practical + Moderate/Low Academic)
- Tier-3: Consistent Academic (High Academic + Low Practical)
- Tier-4: Needs Support (Low Academic + Low Practical)
"""

import logging
from typing import Dict, Any, Tuple

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)


def get_student_tier(acad_score: float, proj_score: float, dssi_score: float = None) -> Tuple[str, str, str]:
    """
    Determine the student's holistic tier and badge description based on 4 quadrants:
    - Tier-1: High Practical (>=68) + High Academic (>=68)
    - Tier-2: High Practical (>=68) + Moderate/Low Academic (<68)
    - Tier-3: Low Practical (<68) + High Academic (>=68)
    - Tier-4: Low Practical (<68) + Low Academic (<68)
    """
    acad = float(acad_score)
    proj = float(proj_score)

    if proj >= 68.0 and acad >= 68.0:
        tier = "Tier-1"
        label = "Deserving Star Talent"
        badge = "🌟 Deserving Star"
    elif proj >= 68.0 and acad < 68.0:
        tier = "Tier-2"
        label = "Practical Gem (Shortlist Alert!)"
        badge = "💎 Practical Gem"
    elif proj < 68.0 and acad >= 68.0:
        tier = "Tier-3"
        label = "Consistent Academic"
        badge = "📚 Academic Star"
    else:
        tier = "Tier-4"
        label = "Needs Support"
        badge = "🛠️ Needs Support"

    return tier, label, badge


def compute_dssi(
    acad_score: float,
    proj_score: float,
    intern_score: float = 50.0,
    extra_score: float = 50.0
) -> Dict[str, Any]:
    """
    Compute 360-degree Deserving Student Shortlist Index.

    Parameters:
        acad_score (float): Academic performance score [0-100]
        proj_score (float): NLP-evaluated project complexity score [0-100]
        intern_score (float): Industry internship & work experience score [0-100]
        extra_score (float): Co-curricular & hackathon score [0-100]

    Returns:
        Dict with dssi_score, tier, label, badge, and breakdown weights.
    """
    # Clamp inputs between 0 and 100
    acad = max(0.0, min(100.0, float(acad_score)))
    proj = max(0.0, min(100.0, float(proj_score)))
    intern = max(0.0, min(100.0, float(intern_score)))
    extra = max(0.0, min(100.0, float(extra_score)))

    # Composite DSSI formula from SRS Section 4.1
    dssi = (0.35 * acad) + (0.35 * proj) + (0.15 * intern) + (0.15 * extra)
    dssi = round(dssi, 2)

    tier, label, badge = get_student_tier(acad, proj, dssi)

    return {
        "dssi_score": dssi,
        "tier": tier,
        "tier_label": label,
        "badge": badge,
        "breakdown": {
            "academic_component": round(0.35 * acad, 2),
            "project_component": round(0.35 * proj, 2),
            "internship_component": round(0.15 * intern, 2),
            "extracurricular_component": round(0.15 * extra, 2)
        },
        "raw_scores": {
            "academic": acad,
            "project": proj,
            "internship": intern,
            "extracurricular": extra
        }
    }


def compute_batch_dssi(student_records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """
    Process a list of student records, compute DSSI scores, and sort by rank descending.
    """
    results = []
    for record in student_records:
        acad = record.get("acad_score", record.get("Academic_Score", 50.0))
        proj = record.get("proj_score", record.get("Project_Score", 50.0))
        intern = record.get("intern_score", record.get("Internship_Score", 50.0))
        extra = record.get("extra_score", record.get("Extra_Score", 50.0))
        roll_id = record.get("roll_id", record.get("Roll_ID", "Unknown"))
        name = record.get("name", record.get("Name", "Student"))

        dssi_res = compute_dssi(acad_score=acad, proj_score=proj, intern_score=intern, extra_score=extra)
        dssi_res["roll_id"] = roll_id
        dssi_res["name"] = name
        results.append(dssi_res)

    # Sort descending by DSSI score
    results.sort(key=lambda x: x["dssi_score"], reverse=True)
    for rank, res in enumerate(results, start=1):
        res["rank"] = rank

    return results

