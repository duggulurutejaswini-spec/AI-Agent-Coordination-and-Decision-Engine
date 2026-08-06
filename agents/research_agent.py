import sqlite3
from config import llm
from langchain_core.prompts import PromptTemplate


class ResearchAgent:

    def __init__(self):
        self.db = "database/hospital.db"

    # -----------------------------
    # Get Doctors from Database
    # -----------------------------
    def get_doctors(self, department):

        conn = sqlite3.connect(self.db)
        conn.row_factory = sqlite3.Row

        cursor = conn.cursor()

        cursor.execute(
            "SELECT * FROM doctors WHERE department=?",
            (department,)
        )

        doctors = cursor.fetchall()

        conn.close()

        return doctors

    # -----------------------------
    # AI Medical Research
    # -----------------------------
    def research(self, query, department):

        prompt = PromptTemplate(
            input_variables=["query", "department"],
            template="""
            You are an AI Medical Research Agent.
            Patient Query:
            {query}

            Department:
            {department}

            Reply in this format only.

            Possible Causes:
            • Cause 1
            • Cause 2
            • Cause 3

            Reason:
            One short sentence.

            Maximum 50 words.
            """
        )

        try:

            response = llm.invoke(
                prompt.format(
                    query=query,
                    department=department
                )
            )

            if isinstance(response.content, list):
                return response.content[0]["text"]

            return str(response.content)

        except Exception as e:
            print("Research Agent Error:", e)
            return f"""
            Possible Causes:
            - Unable to analyze
            Why this department:
            Recommended {department} based on symptoms.
            """