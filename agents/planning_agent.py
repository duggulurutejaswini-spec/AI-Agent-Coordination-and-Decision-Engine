from config import llm
from langchain_core.prompts import PromptTemplate


class PlanningAgent:

    def __init__(self):

        self.prompt = PromptTemplate(
            input_variables=["query"],
            template="""
You are an AI Workflow Planner for a hospital.

Your job is NOT to answer the patient's medical question.

Your job is to generate the workflow that the AI system should follow.

Available workflow steps:

1. Decision Agent
2. Department Detection
3. Doctor Search
4. Appointment Booking
5. Notification

Patient Query:
{query}

Return ONLY the workflow steps.

Example:

1. Decision Agent
2. Department Detection
3. Doctor Search
4. Appointment Booking
5. Notification
"""
        )

    def create_plan(self, query):
        return """
    1. Decision Agent
    2. Department Detection
    3. Doctor Search
    4. Appointment Booking
    5. Notification
    """