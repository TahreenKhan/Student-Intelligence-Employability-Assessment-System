"""
Module: src/engine/recommendation_engine.py
Task 3.2: Personalized Recommendation & Intervention Engine (Developer 3)

Implements the Decision Matrix from SRS Section 8:
- If SEC < 50% (Skill-based weak): Recommend "AWS Certification", "Hands-on GitHub Workshop"
- If AEC < 50% (Ability-based weak): Recommend "Remedial Math Classes", "Logic & Aptitude Bootcamp"
- If DSC < 50% (Core weak): Recommend "Faculty Office Hours", "Peer Mentoring"
- If VEC < 50% (Value weak): Recommend "Ethics Seminar", "Community Project"
- If Project Score < 50% (Practical weak): Recommend "Pair with Industry Mentor & Open-Source Templates"
"""

import logging
from typing import Dict, Any, List, Optional

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)


class PersonalizedInterventionEngine:
    def __init__(self, critical_threshold: float = 50.0, moderate_threshold: float = 70.0, risk_threshold: Optional[float] = None):
        if risk_threshold is not None:
            self.critical_threshold = float(risk_threshold)
        else:
            self.critical_threshold = critical_threshold
        self.moderate_threshold = moderate_threshold

    def evaluate_course_risks(self, grades: Dict[str, float]) -> Dict[str, Any]:
        """
        Flag critical (<50%) and moderate (<70%) risks across course categories.
        """
        sec = grades.get("SEC_Avg", 100.0)
        aec = grades.get("AEC_Avg", 100.0)
        dsc = grades.get("DSC_Avg", 100.0)
        vec = grades.get("VEC_Avg", 100.0)
        proj = grades.get("Project_Score", 100.0)

        return {
            "sec_skill_risk": sec < self.critical_threshold,
            "aec_ability_risk": aec < self.critical_threshold,
            "dsc_core_risk": dsc < self.critical_threshold,
            "vec_value_risk": vec < self.critical_threshold,
            "project_risk": proj < self.critical_threshold,
            "sec_moderate_risk": sec < self.moderate_threshold,
            "aec_moderate_risk": aec < self.moderate_threshold,
            "dsc_moderate_risk": dsc < self.moderate_threshold,
            "vec_moderate_risk": vec < self.moderate_threshold,
            "project_moderate_risk": proj < self.moderate_threshold,
        }

    def generate_recommendations(
        self,
        grades: Dict[str, float],
        student_name: str = "Student",
        tier: str = "Tier-4",
        tier_label: str = ""
    ) -> Dict[str, Any]:
        """
        Generate Tier-Aware diagnostic report and customized recommendation checklist.
        Fully aligned with Revised SRS v2.0.0 Section 5.
        """
        risks = self.evaluate_course_risks(grades)
        action_plan = []
        identified_deficiencies = []

        # 1. Critical Deficit Remediation (< 50%)
        if risks["sec_skill_risk"]:
            identified_deficiencies.append("Critical Skill Enhancement (SEC) Deficiency")
            action_plan.extend([
                {"category": "Skill Enhancement", "action": "Enroll in AWS / Cloud Practitioner Certification Program", "priority": "High"},
                {"category": "Skill Enhancement", "action": "Attend Hands-on GitHub Open Source Workshop", "priority": "Medium"}
            ])

        if risks["aec_ability_risk"]:
            identified_deficiencies.append("Critical Ability Enhancement (AEC) Deficiency")
            action_plan.extend([
                {"category": "Ability Enhancement", "action": "Join Remedial Discrete Math & Logic Classes", "priority": "High"},
                {"category": "Ability Enhancement", "action": "Complete weekly Logic & Aptitude Bootcamp quizzes", "priority": "Medium"}
            ])

        if risks["dsc_core_risk"]:
            identified_deficiencies.append("Critical Discipline Core (DSC) Deficiency")
            action_plan.extend([
                {"category": "Core Engineering", "action": "Book 1-on-1 Faculty Office Hours for OS & Database review", "priority": "High"},
                {"category": "Core Engineering", "action": "Pair with Peer Mentor for weekly revision sessions", "priority": "Medium"}
            ])

        if risks["vec_value_risk"]:
            identified_deficiencies.append("Critical Value Education (VEC) Deficiency")
            action_plan.extend([
                {"category": "Value & Ethics", "action": "Attend Engineering Ethics & Social Responsibility Seminar", "priority": "Low"},
                {"category": "Value & Ethics", "action": "Participate in local Community Service Environmental Project", "priority": "Low"}
            ])

        if risks["project_risk"]:
            identified_deficiencies.append("Critical Practical Project Deficiency")
            action_plan.extend([
                {"category": "Practical Projects", "action": "Pair with Alumni Industry Mentor for Capstone guidance", "priority": "High"},
                {"category": "Practical Projects", "action": "Fork and build starter open-source full-stack repo templates", "priority": "High"}
            ])

        # 2. Tier-Aware & Moderate Deficit (< 70%) Targeted Guidance
        tier_str = str(tier).upper()
        if not action_plan:
            if "1" in tier_str:
                # Tier-1 (Deserving Star)
                action_plan.append({
                    "category": "Excellence Track",
                    "action": "Maintain high performance; apply for competitive Industry Hackathons and Research Publications.",
                    "priority": "High"
                })
            elif "2" in tier_str:
                # Tier-2 (Practical Gem): Needs Theory & Math Boost
                identified_deficiencies.append("Academic Core Theory Gap (Tier-2 Practical Gem)")
                action_plan.extend([
                    {"category": "Theory Boost", "action": "Book 1-on-1 Faculty Office Hours to raise Core Theory marks to match high practical skills.", "priority": "High"},
                    {"category": "Academic Revision", "action": "Join weekly peer revision group for OS, DBMS, and Mathematics.", "priority": "Medium"}
                ])
            elif "3" in tier_str:
                # Tier-3 (Consistent Academic): Needs Practical & Open-Source Boost
                identified_deficiencies.append("Practical Project Gap (Tier-3 Academic Star)")
                action_plan.extend([
                    {"category": "Practical Boost", "action": "Attend hands-on GitHub Open Source Workshop and build full-stack portfolio repos.", "priority": "High"},
                    {"category": "Industry Project", "action": "Apply for Capstone Industry Internship or mentor-guided software project.", "priority": "Medium"}
                ])
            else:
                # Tier-4 (Needs Support): Comprehensive Foundation Support Track
                identified_deficiencies.append("Comprehensive Academic & Practical Support Needed (Tier-4)")
                
                # Highlight specific moderate deficit categories (< 70%) if present
                if risks["dsc_moderate_risk"]:
                    action_plan.append({"category": "Core Engineering", "action": "Book 1-on-1 Faculty Office Hours for OS & Database review.", "priority": "High"})
                if risks["aec_moderate_risk"]:
                    action_plan.append({"category": "Ability Enhancement", "action": "Join Remedial Discrete Math & Logic Classes.", "priority": "High"})
                if risks["sec_moderate_risk"]:
                    action_plan.append({"category": "Skill Enhancement", "action": "Attend Hands-on GitHub Open Source Workshop.", "priority": "Medium"})
                if risks["project_moderate_risk"]:
                    action_plan.append({"category": "Practical Projects", "action": "Pair with Alumni Industry Mentor for Capstone guidance.", "priority": "High"})
                
                if not action_plan:
                    action_plan.extend([
                        {"category": "Foundation Support", "action": "Join mandatory Peer Mentoring & Academic Revision Sessions.", "priority": "High"},
                        {"category": "Skill Development", "action": "Complete weekly Logic, Aptitude, and Coding Bootcamp modules.", "priority": "Medium"}
                    ])

        return {
            "student_name": student_name,
            "tier": tier,
            "tier_label": tier_label,
            "deficiency_count": len(identified_deficiencies),
            "deficiencies": identified_deficiencies,
            "risk_flags": risks,
            "action_plan": action_plan,
            "intervention_status": "Intervention Needed" if ("4" in tier_str or "2" in tier_str or "3" in tier_str or identified_deficiencies) else "On Track"
        }
