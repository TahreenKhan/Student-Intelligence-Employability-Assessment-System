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
from typing import Dict, Any, List

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)


class PersonalizedInterventionEngine:
    def __init__(self, risk_threshold: float = 50.0):
        self.risk_threshold = risk_threshold

    def evaluate_course_risks(self, grades: Dict[str, float]) -> Dict[str, bool]:
        """
        Flag whether a student is at risk in Skill, Ability, Core, Value, or Practical Project.
        """
        return {
            "sec_skill_risk": grades.get("SEC_Avg", 100.0) < self.risk_threshold,
            "aec_ability_risk": grades.get("AEC_Avg", 100.0) < self.risk_threshold,
            "dsc_core_risk": grades.get("DSC_Avg", 100.0) < self.risk_threshold,
            "vec_value_risk": grades.get("VEC_Avg", 100.0) < self.risk_threshold,
            "project_risk": grades.get("Project_Score", 100.0) < self.risk_threshold,
        }

    def generate_recommendations(self, grades: Dict[str, float], student_name: str = "Student") -> Dict[str, Any]:
        """
        Generate actionable diagnostic report and customized checklist of recommendations.
        """
        risks = self.evaluate_course_risks(grades)
        action_plan = []
        identified_deficiencies = []

        if risks["sec_skill_risk"]:
            identified_deficiencies.append("Skill Enhancement (SEC) Deficiency")
            action_plan.extend([
                {"category": "Skill Enhancement", "action": "Enroll in AWS / Cloud Practitioner Certification Program", "priority": "High"},
                {"category": "Skill Enhancement", "action": "Attend Hands-on GitHub Open Source Workshop", "priority": "Medium"}
            ])

        if risks["aec_ability_risk"]:
            identified_deficiencies.append("Ability Enhancement (AEC) Deficiency")
            action_plan.extend([
                {"category": "Ability Enhancement", "action": "Join Remedial Discrete Math & Logic Classes", "priority": "High"},
                {"category": "Ability Enhancement", "action": "Complete weekly Logic & Aptitude Bootcamp quizzes", "priority": "Medium"}
            ])

        if risks["dsc_core_risk"]:
            identified_deficiencies.append("Discipline Specific Core (DSC) Deficiency")
            action_plan.extend([
                {"category": "Core Engineering", "action": "Book 1-on-1 Faculty Office Hours for OS & Database review", "priority": "High"},
                {"category": "Core Engineering", "action": "Pair with Peer Mentor for weekly revision sessions", "priority": "Medium"}
            ])

        if risks["vec_value_risk"]:
            identified_deficiencies.append("Value Education (VEC) Deficiency")
            action_plan.extend([
                {"category": "Value & Ethics", "action": "Attend Engineering Ethics & Social Responsibility Seminar", "priority": "Low"},
                {"category": "Value & Ethics", "action": "Participate in local Community Service Environmental Project", "priority": "Low"}
            ])

        if risks["project_risk"]:
            identified_deficiencies.append("Practical Project Deficiency")
            action_plan.extend([
                {"category": "Practical Projects", "action": "Pair with Alumni Industry Mentor for Capstone guidance", "priority": "High"},
                {"category": "Practical Projects", "action": "Fork and build starter open-source full-stack repo templates", "priority": "High"}
            ])

        if not action_plan:
            action_plan.append({
                "category": "Excellence Track",
                "action": "Maintain high performance; apply for competitive Industry Hackathons and Research Publications.",
                "priority": "Maintenance"
            })

        return {
            "student_name": student_name,
            "deficiency_count": len(identified_deficiencies),
            "deficiencies": identified_deficiencies,
            "risk_flags": risks,
            "action_plan": action_plan,
            "intervention_status": "Intervention Needed" if identified_deficiencies else "On Track"
        }
