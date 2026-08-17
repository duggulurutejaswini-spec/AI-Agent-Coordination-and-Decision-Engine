import json
from config import llm
from langchain_core.prompts import PromptTemplate


class PlanningAgent:

    def __init__(self):

        self.prompt = PromptTemplate(
            input_variables=["query"],
            template="""
    You are an AI Workflow Planning Agent for a hospital multi-agent system.

    Analyze the user's request and generate ONLY the agents required
    to handle that request.

        Available agents:

        - Decision Agent
        - Department Detection
        - Doctor Search
        - Appointment Booking
        - Notification Agent
        - History Agent
        - Research Agent
        - Analysis Agent
        - External API

    Workflow rules:

    1. Do NOT include every agent for every request.

    2. Select only the agents required for the user's request.

    3. Keep agents in the correct execution order.

    4. For emergency or potentially serious symptoms:
    Decision Agent must be included first.

    5. For any medical symptoms, physical complaints, pain, or medical conditions:
    Include:
    Decision Agent
    Department Detection
    Doctor Search
    Research Agent

    6. When a user explicitly requests a doctor specialty, such as
    cardiologist, dermatologist, or neurologist:
    Department Detection
    Doctor Search

    7. Use Doctor Search when the user wants to find or consult a doctor.

    8. For appointment requests, use this order:

    Department Detection
    → Doctor Search
    → Appointment Booking

    9. Notification Agent should only be included after Appointment Booking.
    It represents a conditional step that executes only if booking succeeds.

    10. Use History Agent when the user asks about previous appointments,
        patient history, or past consultations.

    11. Use Research Agent when the user asks for medical information,
        treatment information, or research.

    12. Use Analysis Agent when multiple pieces of information need to be
        compared or analyzed before making a recommendation.

    13. Use External API when the user explicitly asks to retrieve,
    fetch, or get information from an external API or external system.

    14. For an explicit external API request, use only External API
        unless another agent is genuinely required.   

    User Query:
    {query}

    Return ONLY valid JSON.

    Use exactly this format:

    {{
        "workflow": [
            "Agent Name 1",
            "Agent Name 2"
        ]
    }}
    """,
        )

    def create_plan(self, query):

        try:

            formatted_prompt = self.prompt.format(
                query=query
            )

            response = llm.invoke(
                formatted_prompt
            )

            # Get response content
            plan_text = response.content

            # Handle list response
            if isinstance(plan_text, list):

                extracted_text = ""

                for item in plan_text:

                    if isinstance(item, str):
                        extracted_text += item

                    elif isinstance(item, dict):
                        extracted_text += item.get("text", "")

                    else:
                        extracted_text += str(item)

                plan_text = extracted_text

            # Convert to string safely
            plan_text = str(plan_text).strip()

            print("\nRAW PLANNING AGENT RESPONSE:")
            print(plan_text)

            # Remove markdown code blocks if present
            if plan_text.startswith("```json"):
                plan_text = plan_text.replace(
                    "```json", ""
                ).replace(
                    "```", ""
                ).strip()

            elif plan_text.startswith("```"):
                plan_text = plan_text.replace(
                    "```", ""
                ).strip()

            # Convert JSON string to Python dictionary
            plan = json.loads(plan_text)

            if isinstance(plan, dict) and "workflow" in plan and isinstance(plan["workflow"], list):
                return plan

            return self.create_fallback_plan(query)

        except Exception as e:

            print("Planning Agent Error:", e)

            return self.create_fallback_plan(query)

    def create_fallback_plan(self, query):
        """
        Deterministic fallback plan generator when LLM is offline or quota-limited.
        """
        q = query.lower().strip()
        # External API
        if any(
            w in q
            for w in [
                "external api",
                "external system",
                "fetch from api",
                "get from api",
                "retrieve from api",
            ]
        ):
            return {"workflow": ["External API"]}

        # Emergency
        if any(
            w in q
            for w in [
                "severe chest pain",
                "difficulty breathing",
                "can't breathe",
                "cannot breathe",
                "unconscious",
                "heavy bleeding",
                "stroke",
                "heart attack",
                "cardiac arrest",
                "choking",
                "spruha thappipoyaru",
                "spruha ledu",
                "swasa andatam ledu",
                "gunde noppi",
                "poisoning",
                "poison",
                "bleeding heavily",
            ]
        ):
            return {"workflow": ["Decision Agent"]}

        # Cancellation
        if any(
            w in q
            for w in [
                "cancel appointment",
                "cancel my appointment",
                "cancel booking",
                "cancel the appointment",
                "appointment cancel",
                "appointment cancel chey",
                "cancel chey",
                "cancel my booking",
                "i want to cancel",
            ]
        ):
            return {"workflow": ["Appointment Booking"]}

        # Previous appointments / History
        if any(
            w in q
            for w in [
                "previous appointment",
                "previous appointments",
                "past appointment",
                "appointment history",
                "my appointment",
                "my history",
                "history",
                "past visit",
                "patha appointment",
                "appointments choopinchu",
            ]
        ):
            return {"workflow": ["History Agent"]}

        # Booking
        if any(w in q for w in [
            "book", "schedule", "appointment", "book chey", "book cheyyali", 
            "appointment kavali", "doctor ni kalavali", "slot kavali"
        ]):
            return {
                "workflow": [
                    "Department Detection",
                    "Doctor Search",
                    "Appointment Booking",
                    "Notification Agent",
                ]
            }

        # Explicit Doctor / Specialist Search (when user requests a specialist, not reporting symptoms)
        symptom_indicators = [
            "pain", "ache", "fever", "cough", "rash", "acne", "pimple", "itching",
            "duradha", "dizziness", "noppi", "vomiting", "nausea", "manta", "acidity",
            "aayasam", "breathless", "cramps", "infection", "jwaram", "neerasam", "bleeding"
        ]
        has_symptoms = any(s in q for s in symptom_indicators)

        doctor_specialty_terms = [
            "cardiologist", "dermatologist", "neurologist", "orthopedic", "orthopedist",
            "pediatrician", "physician", "gynecologist", "gastroenterologist", "pulmonologist",
            "ophthalmologist", "ent doctor", "ent specialist", "doctor", "specialist",
            "i need a doctor", "i want a doctor", "show me a doctor", "show me an ent",
            "consult a", "consult an", "see a doctor", "see a specialist"
        ]

        if any(w in q for w in doctor_specialty_terms) and not has_symptoms:
            return {
                "workflow": [
                    "Department Detection",
                    "Doctor Search",
                ]
            }

        # Medical symptoms / Research
        if any(
            w in q
            for w in [
                "symptom",
                "symptoms",
                "causes of",
                "what causes",
                "treatment",
                "tell me about",
                "what is",
                "headache",
                "migraine",
                "pain",
                "rash",
                "acne",
                "chest",
                "thalanoppi",
                "thala noppi",
                "gunde noppi",
                "duradha",
                "dizziness",
                "thala thiragadam",
                "itching",
                "vomiting",
                "fever",
                "nausea",
                "bp",
                "blood pressure",
                "heart",
                "skin",
                "nerve",
                "noppi",
                "kadupu noppi",
                "kadupulo manta",
                "stomach",
                "acidity",
                "gas",
                "knee pain",
                "back pain",
                "joint",
                "nadumu noppi",
                "keella noppulu",
                "asthma",
                "cough",
                "daggu",
                "child",
                "baby",
                "pillala",
                "periods",
                "pcod",
                "pregnancy",
                "ear pain",
                "eye",
                "throat",
                "jwaram",
                "neerasam"
            ]
        ):
            return {
                "workflow": [
                    "Decision Agent",
                    "Department Detection",
                    "Doctor Search",
                    "Research Agent",
                ]
            }

        # Doctor Search fallback
        if any(
            w in q
            for w in [
                "cardiologist",
                "dermatologist",
                "neurologist",
                "orthopedic",
                "orthopedist",
                "pediatrician",
                "physician",
                "gynecologist",
                "gastroenterologist",
                "pulmonologist",
                "ophthalmologist",
                "ent specialist",
                "doctor",
                "specialist",
            ]
        ):
            return {
                "workflow": [
                    "Department Detection",
                    "Doctor Search",
                ]
            }

        # Default fallback
        return {
            "workflow": [
                "Decision Agent",
                "Department Detection",
                "Doctor Search",
            ]
        }


