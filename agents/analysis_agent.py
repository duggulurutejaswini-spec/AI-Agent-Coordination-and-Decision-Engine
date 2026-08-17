from config import llm
from langchain_core.prompts import PromptTemplate
import json


class AnalysisAgent:
    """
    Analysis Agent responsible for multi-criteria comparison,
    decision analysis, symptom severity ranking, and doctor/slot optimization.
    """

    def __init__(self):
        self.prompt = PromptTemplate(
            input_variables=["query", "context"],
            template="""
            You are an AI Healthcare Analysis Agent.
            Analyze the following patient query and context to provide a structured multi-criteria analysis.

            Patient Query: {query}
            Context: {context}

            Provide a concise analysis in JSON format with keys:
            - "severity_level": "Low" | "Moderate" | "High" | "Critical"
            - "urgency_score": integer from 1 (lowest) to 10 (highest)
            - "recommendation_summary": brief summary of recommendation
            - "key_factors": list of main decision factors
            """
        )

    def analyze_severity_and_priority(self, query):
        """
        Assess severity and priority score for clinical triaging.
        """
        q_lower = query.lower().strip()

        # Deterministic emergency / critical check
        critical_keywords = [
            "chest pain", "difficulty breathing", "stroke", "heart attack",
            "unconscious", "heavy bleeding", "loss of consciousness"
        ]
        if any(kw in q_lower for kw in critical_keywords):
            return {
                "severity_level": "Critical",
                "urgency_score": 10,
                "recommendation_summary": "Immediate emergency room evaluation required.",
                "key_factors": ["High-risk symptoms", "Potential life-threatening condition"],
                "recommended_action": "Emergency Department"
            }

        high_keywords = ["severe pain", "high fever", "vomiting blood", "fracture", "head injury"]
        if any(kw in q_lower for kw in high_keywords):
            return {
                "severity_level": "High",
                "urgency_score": 8,
                "recommendation_summary": "Urgent specialist consultation recommended today.",
                "key_factors": ["Severe acute symptoms", "Rapid onset"],
                "recommended_action": "Urgent Care / Specialist"
            }

        moderate_keywords = ["rash", "migraine", "persistent cough", "joint pain", "allergy"]
        if any(kw in q_lower for kw in moderate_keywords):
            return {
                "severity_level": "Moderate",
                "urgency_score": 5,
                "recommendation_summary": "Standard outpatient specialist consultation recommended.",
                "key_factors": ["Sub-acute symptoms", "Specialist evaluation indicated"],
                "recommended_action": "Outpatient Appointment"
            }

        # Low / routine
        return {
            "severity_level": "Low",
            "urgency_score": 2,
            "recommendation_summary": "Routine medical consultation or preventive check-up.",
            "key_factors": ["Non-urgent query", "General wellness or follow-up"],
            "recommended_action": "Regular Scheduling"
        }

    def compare_doctor_options(self, query, doctors):
        """
        Compare multiple doctor profiles and recommend the optimal match.
        """
        if not doctors:
            return {"recommended_doctor": None, "analysis": "No doctors available to compare."}

        if len(doctors) == 1:
            return {
                "recommended_doctor": doctors[0],
                "analysis": f"Single specialist available: {doctors[0].get('name')} in {doctors[0].get('department')}."
            }

        # Multi-doctor comparison
        q_lower = query.lower()
        preferred_time = None
        if "morning" in q_lower or "am" in q_lower:
            preferred_time = "AM"
        elif "afternoon" in q_lower or "evening" in q_lower or "pm" in q_lower:
            preferred_time = "PM"

        best_match = doctors[0]
        if preferred_time:
            for doc in doctors:
                if preferred_time in doc.get("available_time", ""):
                    best_match = doc
                    break

        return {
            "recommended_doctor": best_match,
            "all_options": [d.get("name") for d in doctors],
            "analysis": f"Matched {best_match.get('name')} based on specialty and schedule availability."
        }

    def synthesize_decision(self, query, department, doctors, research_summary=None):
        """
        Synthesize multi-agent inputs into a cohesive decision analysis report.
        """
        severity = self.analyze_severity_and_priority(query)
        doc_comparison = self.compare_doctor_options(query, doctors)

        return {
            "query": query,
            "department": department,
            "severity_assessment": severity,
            "doctor_comparison": doc_comparison,
            "research_context": research_summary or "Standard clinical protocol",
            "status": "Analysis Completed"
        }
