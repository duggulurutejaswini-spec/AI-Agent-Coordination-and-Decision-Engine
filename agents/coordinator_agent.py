from agents.doctor_agent import DoctorAgent
from agents.appointment_agent import AppointmentAgent
from agents.notification_agent import NotificationAgent
from agents.decision_agent import DecisionAgent
from agents.planning_agent import PlanningAgent
from agents.research_agent import ResearchAgent
from agents.history_agent import HistoryAgent
from agents.logging_agent import LoggingAgent
from agents.analysis_agent import AnalysisAgent
from tools.external_api_tool import get_external_information
from config import llm
from langchain_core.prompts import PromptTemplate

from memory.shared_memory import SharedMemory
from memory.short_memory import ShortTermMemory
from memory.long_memory import LongTermMemory

import time

VALID_DEPARTMENTS = [
    "Cardiology",
    "Dermatology",
    "Neurology",
    "Orthopedics",
    "Pediatrics",
    "General Medicine",
    "Gynecology",
    "Gastroenterology",
    "Pulmonology",
    "ENT & Ophthalmology",
]

DOCTOR_LOOKUP_MAP = {
    # 1. Cardiology
    "dr. ravi": (1, "Dr. Ravi", "Cardiology"),
    "dr ravi": (1, "Dr. Ravi", "Cardiology"),
    "ravi": (1, "Dr. Ravi", "Cardiology"),
    "cardiologist": (1, "Dr. Ravi", "Cardiology"),
    "cardiology": (1, "Dr. Ravi", "Cardiology"),

    # 2. Dermatology
    "dr. priya": (2, "Dr. Priya", "Dermatology"),
    "dr priya": (2, "Dr. Priya", "Dermatology"),
    "priya": (2, "Dr. Priya", "Dermatology"),
    "dermatologist": (2, "Dr. Priya", "Dermatology"),
    "dermatology": (2, "Dr. Priya", "Dermatology"),

    # 3. Neurology
    "dr. kumar": (3, "Dr. Kumar", "Neurology"),
    "dr kumar": (3, "Dr. Kumar", "Neurology"),
    "kumar": (3, "Dr. Kumar", "Neurology"),
    "neurologist": (3, "Dr. Kumar", "Neurology"),
    "neurology": (3, "Dr. Kumar", "Neurology"),

    # 4. Orthopedics
    "dr. rajesh varma": (4, "Dr. Rajesh Varma", "Orthopedics"),
    "dr rajesh varma": (4, "Dr. Rajesh Varma", "Orthopedics"),
    "dr. rajesh": (4, "Dr. Rajesh Varma", "Orthopedics"),
    "dr rajesh": (4, "Dr. Rajesh Varma", "Orthopedics"),
    "rajesh": (4, "Dr. Rajesh Varma", "Orthopedics"),
    "orthopedic": (4, "Dr. Rajesh Varma", "Orthopedics"),
    "orthopedics": (4, "Dr. Rajesh Varma", "Orthopedics"),
    "orthopedist": (4, "Dr. Rajesh Varma", "Orthopedics"),

    # 5. Pediatrics
    "dr. ananya reddy": (5, "Dr. Ananya Reddy", "Pediatrics"),
    "dr ananya reddy": (5, "Dr. Ananya Reddy", "Pediatrics"),
    "dr. ananya": (5, "Dr. Ananya Reddy", "Pediatrics"),
    "dr ananya": (5, "Dr. Ananya Reddy", "Pediatrics"),
    "ananya": (5, "Dr. Ananya Reddy", "Pediatrics"),
    "pediatrician": (5, "Dr. Ananya Reddy", "Pediatrics"),
    "pediatrics": (5, "Dr. Ananya Reddy", "Pediatrics"),

    # 6. General Medicine
    "dr. suresh gupta": (6, "Dr. Suresh Gupta", "General Medicine"),
    "dr suresh gupta": (6, "Dr. Suresh Gupta", "General Medicine"),
    "dr. suresh": (6, "Dr. Suresh Gupta", "General Medicine"),
    "dr suresh": (6, "Dr. Suresh Gupta", "General Medicine"),
    "suresh": (6, "Dr. Suresh Gupta", "General Medicine"),
    "general medicine": (6, "Dr. Suresh Gupta", "General Medicine"),
    "physician": (6, "Dr. Suresh Gupta", "General Medicine"),
    "general physician": (6, "Dr. Suresh Gupta", "General Medicine"),

    # 7. Gynecology
    "dr. sunita rao": (7, "Dr. Sunita Rao", "Gynecology"),
    "dr sunita rao": (7, "Dr. Sunita Rao", "Gynecology"),
    "dr. sunita": (7, "Dr. Sunita Rao", "Gynecology"),
    "dr sunita": (7, "Dr. Sunita Rao", "Gynecology"),
    "sunita": (7, "Dr. Sunita Rao", "Gynecology"),
    "gynecologist": (7, "Dr. Sunita Rao", "Gynecology"),
    "gynecology": (7, "Dr. Sunita Rao", "Gynecology"),

    # 8. Gastroenterology
    "dr. vikram patil": (8, "Dr. Vikram Patil", "Gastroenterology"),
    "dr vikram patil": (8, "Dr. Vikram Patil", "Gastroenterology"),
    "dr. vikram": (8, "Dr. Vikram Patil", "Gastroenterology"),
    "dr vikram": (8, "Dr. Vikram Patil", "Gastroenterology"),
    "vikram": (8, "Dr. Vikram Patil", "Gastroenterology"),
    "gastroenterologist": (8, "Dr. Vikram Patil", "Gastroenterology"),
    "gastroenterology": (8, "Dr. Vikram Patil", "Gastroenterology"),
    "gastro": (8, "Dr. Vikram Patil", "Gastroenterology"),

    # 9. Pulmonology
    "dr. sneha kulkarni": (9, "Dr. Sneha Kulkarni", "Pulmonology"),
    "dr sneha kulkarni": (9, "Dr. Sneha Kulkarni", "Pulmonology"),
    "dr. sneha": (9, "Dr. Sneha Kulkarni", "Pulmonology"),
    "dr sneha": (9, "Dr. Sneha Kulkarni", "Pulmonology"),
    "sneha": (9, "Dr. Sneha Kulkarni", "Pulmonology"),
    "pulmonologist": (9, "Dr. Sneha Kulkarni", "Pulmonology"),
    "pulmonology": (9, "Dr. Sneha Kulkarni", "Pulmonology"),

    # 10. ENT & Ophthalmology
    "dr. manoj sharma": (10, "Dr. Manoj Sharma", "ENT & Ophthalmology"),
    "dr manoj sharma": (10, "Dr. Manoj Sharma", "ENT & Ophthalmology"),
    "dr. manoj": (10, "Dr. Manoj Sharma", "ENT & Ophthalmology"),
    "dr manoj": (10, "Dr. Manoj Sharma", "ENT & Ophthalmology"),
    "manoj": (10, "Dr. Manoj Sharma", "ENT & Ophthalmology"),
    "ophthalmologist": (10, "Dr. Manoj Sharma", "ENT & Ophthalmology"),
    "ent specialist": (10, "Dr. Manoj Sharma", "ENT & Ophthalmology"),
    "ent": (10, "Dr. Manoj Sharma", "ENT & Ophthalmology"),
    "ophthalmology": (10, "Dr. Manoj Sharma", "ENT & Ophthalmology"),
}


class CoordinatorAgent:


    def __init__(self):
        self.conversation_state = {"pending_action": None, "pending_booking": {}}
        self.doctor_agent = DoctorAgent()
        self.appointment_agent = AppointmentAgent()
        self.notification_agent = NotificationAgent()
        self.decision_agent = DecisionAgent()
        self.planning_agent = PlanningAgent()
        self.research_agent = ResearchAgent()
        self.history_agent = HistoryAgent()
        self.logging_agent = LoggingAgent()
        self.analysis_agent = AnalysisAgent()

        # Memory Systems
        self.shared_memory = SharedMemory()
        self.short_memory = ShortTermMemory()
        self.long_memory = LongTermMemory()
    def get_long_term_context(self, patient_name=None, phone=None):

        try:

            history = self.long_memory.get_patient_history(
                patient_name=patient_name,
                phone=phone
            )

            if history:

                print("\n========== LONG-TERM MEMORY ==========")

                for record in history[:5]:

                    print(
                        f"Previous Appointment: "
                        f"{record['doctor_name']} | "
                        f"{record['department']} | "
                        f"{record['appointment_date']} | "
                        f"{record['slot_time']}"
                    )

                print("======================================\n")

            return history

        except Exception as e:

            print("Long-Term Memory Error:", e)

            return []
    def process_query(self, query):

        try:
            return self._process_query_internal(query)

        except Exception as e:

            print("Coordinator Agent Critical Error:", e)

            try:
                self.logging_agent.log(
                    "Coordinator Agent",
                    f"Critical Error: {str(e)}",
                    "Failed"
                )
            except Exception as log_error:
                print("Logging Error:", log_error)

            return {
                "response": (
                    "Sorry, something unexpected went wrong while "
                    "processing your request. Please try again."
                ),
                "history": [],
                "research": "",
                "activities": [
                    "❌ Coordinator Error",
                    "⚠️ Workflow Safely Stopped"
                ]
            }
    # ------------------------------------
    # Process AI Query
    # ------------------------------------
    def _process_query_internal(self, query):
        start_time = time.time()
        try:
            print("\n===== Coordinator Agent Started =====")
            print("User Query:", query)
            history_response=None

            # -----------------------------------
            # CHECK CONVERSATION STATE FIRST
            # -----------------------------------
            pending_action = self.conversation_state.get("pending_action")

            if pending_action:
                print("\n========== PENDING CONVERSATION ==========")
                print("Pending Action:", pending_action)
                print("User Response:", query)

                query_lower = query.lower().strip()
                query_strip = query.strip()

                # 1. Cancellation check
                cancel_keywords = ["cancel", "cancel it", "cancel appointment", "stop", "nevermind", "no thanks"]
                if any(cw in query_lower for cw in cancel_keywords):
                    self.conversation_state.clear()
                    self.shared_memory.delete("pending_booking")
                    return {
                        "response": "Your pending appointment booking has been cancelled.",
                        "history": [],
                        "research": "",
                        "activities": ["❌ Booking Cancelled", "✔ Conversation State Cleared"],
                    }

                # 2. Fresh intent detection (New Doctor, New Booking Command, Symptoms, Directory Query)
                fresh_request_keywords = [
                    "what doctors", "which doctors", "available doctors", "show all doctors", "list all doctors", "list of doctors", "who are the doctors",
                    "i need a doctor", "i want a doctor", "find a doctor", "need doctor",
                    "want to book", "i want to book", "book an appointment with", "appointment with dr", "book dr",
                    "dr. ravi", "dr ravi", "dr. priya", "dr priya", "dr. kumar", "dr kumar",
                    "dr. rajesh", "dr rajesh", "dr. ananya", "dr ananya", "dr. suresh", "dr suresh",
                    "dr. sunita", "dr sunita", "dr. vikram", "dr vikram", "dr. sneha", "dr sneha", "dr. manoj", "dr manoj",
                    "cardiologist", "dermatologist", "neurologist", "orthopedic", "pediatrician", "physician", "gynecologist", "gastroenterologist", "pulmonologist", "ophthalmologist", "ent",
                    "chest pain", "headache", "migraine", "dizziness", "skin", "rash", "acne", "pimple",
                    "heart", "bp", "blood pressure", "pain", "difficulty breathing", "cannot breathe", "can't breathe",
                    "knee pain", "back pain", "stomach", "acidity", "fever", "cough", "asthma", "child", "baby",
                    "previous appointment", "my appointments", "history"
                ]


                import re
                is_new_request = any(
                    kw in query_lower
                    for kw in fresh_request_keywords
                )

                # -------------------------------------------------
                # IMPORTANT:
                # If we are already inside a pending booking,
                # booking-detail messages should NOT be treated
                # as a fresh request.
                # -------------------------------------------------

                if pending_action == "WAITING_FOR_PHONE":

                    # Phone number / patient name + phone
                    has_phone = bool(re.search(r'\b[6-9]\d{9}\b', query_strip))

                    # Examples:
                    # "9999999999"
                    # "Ravi Kumar, phone 9999999999"
                    # "book it for Ravi Kumar, phone 9999999999"
                    if has_phone:
                        is_new_request = False

                elif pending_action == "WAITING_FOR_PATIENT_NAME":

                    # If user is providing name/details, continue pending flow.
                    # Only treat it as fresh request when they clearly ask
                    # for a completely different doctor/appointment.
                    has_booking_details = bool(
                        re.search(r'\b[6-9]\d{9}\b', query_strip)
                    )

                    if has_booking_details:
                        is_new_request = False

                elif pending_action == "WAITING_FOR_TIME":

                    # Time responses should always continue pending booking.
                    has_time = bool(
                        re.search(
                            r'\b\d{1,2}(?::\d{2})?\s*(?:AM|PM)\b',
                            query_strip,
                            re.IGNORECASE
                        )
                    )

                    if has_time:
                        is_new_request = False

                elif pending_action == "WAITING_FOR_ALTERNATIVE_SLOT":

                    # Alternative slot selections should continue pending booking.
                    has_time = bool(
                        re.search(
                            r'\b\d{1,2}(?::\d{2})?\s*(?:AM|PM)\b',
                            query_strip,
                            re.IGNORECASE
                        )
                    )

                    if has_time or any(
                        word in query_lower
                        for word in [
                            "first",
                            "second",
                            "third",
                            "1st",
                            "2nd",
                            "3rd",
                            "that one",
                            "book that",
                            "yes",
                            "sure",
                            "ok"
                        ]
                    ):
                        is_new_request = False


                # -------------------------------------------------
                # ONLY CLEAR PENDING STATE IF IT IS REALLY A
                # COMPLETELY NEW REQUEST
                # -------------------------------------------------

                if is_new_request:

                    print(
                        "\n========== FRESH REQUEST / INTENT DETECTED: "
                        "CLEARING PENDING ACTION =========="
                    )

                    self.conversation_state.clear()
                    self.shared_memory.delete("pending_booking")

                    # Continue into normal workflow

                else:

                    # Continue the existing booking conversation
                    return self.handle_pending_action(query)

            # -----------------------------------
            # GENERAL DOCTOR DIRECTORY & HELP QUERIES
            # -----------------------------------
            query_strip = query.strip()
            query_lower = query_strip.lower()

            # -----------------------------------
            # CANCEL EXISTING BOOKED APPOINTMENT
            # -----------------------------------
            cancel_booked_phrases = [
                "cancel appointment", "cancel my appointment", "cancel booking", "cancel the appointment",
                "appointment cancel", "appointment cancel chey", "cancel chey", "cancel my booking",
                "i want to cancel my appointment", "i want to cancel appointment", "cancel consultation",
                "cancel my visit", "cancel my slot"
            ]
            if any(p in query_lower for p in cancel_booked_phrases):
                import re
                phone_match = re.search(r'\b[6-9]\d{9}\b', query)
                phone = phone_match.group() if phone_match else self.shared_memory.get("phone")
                
                # Check for explicit ID e.g. "appointment 5", "#5", "id 5"
                id_match = re.search(r'(?:appointment|id|#)\s*(\d+)', query_lower)
                appt_id = int(id_match.group(1)) if id_match else None

                # Check for patient name in query or memory
                patient_name = self.shared_memory.get("patient_name")
                
                # Check for doctor name in query
                doc_name = None
                for doc_key, doc_info in DOCTOR_LOOKUP_MAP.items():
                    if doc_key in query_lower:
                        doc_name = doc_info[1]
                        break

                if appt_id or phone or patient_name:
                    cancel_res = self.appointment_agent.cancel_appointment(
                        appointment_id=appt_id,
                        patient_name=patient_name,
                        phone=phone,
                        doctor_name=doc_name
                    )
                    if cancel_res.get("success"):
                        self.logging_agent.log("Appointment Agent", "Appointment Cancelled", "Success")
                        return {
                            "response": f"✔ **Appointment Cancelled Successfully**\n\n{cancel_res.get('message')}\n\nYour consultation slot has been released.",
                            "history": [],
                            "research": "",
                            "activities": ["✔ Appointment Cancelled", "✔ Slot Released"],
                        }
                    else:
                        return {
                            "response": f"⚠️ {cancel_res.get('message', 'No matching appointment found to cancel.')}\n\nPlease verify your registered phone number or patient name.",
                            "history": [],
                            "research": "",
                            "activities": ["❌ Cancellation Failed"],
                        }
                else:
                    self.conversation_state["pending_action"] = "WAITING_FOR_CANCEL_DETAILS"
                    return {
                        "response": (
                            "Sure, I can help you cancel your appointment.\n\n"
                            "Please provide your **registered 10-digit phone number** or **patient name** (or appointment ID) to find and cancel your booking."
                        ),
                        "history": [],
                        "research": "",
                        "activities": ["⏳ Waiting for Cancellation Details"],
                    }

            # -----------------------------------
            # GENERAL GREETINGS & CASUAL CONVERSATION
            # -----------------------------------
            greeting_words = [

                "hello", "hi", "hey", "good morning", "good afternoon", "good evening",
                "greetings", "howdy", "namaste", "vanakkam", "help", "who are you"
            ]
            if query_lower in greeting_words or any(query_lower.startswith(f"{g} ") for g in ["hello", "hi", "hey", "good morning", "good afternoon", "good evening"]):
                return {
                    "response": (
                        "Hello! 👋 I'm your AI Healthcare Assistant. I can help you find a specialist, "
                        "check appointment availability, book consultations, and view previous visits. "
                        "How can I assist you today?"
                    ),
                    "history": [],
                    "research": "",
                    "activities": ["✔ Greeting Response Generated"],
                }

            # -----------------------------------
            # GENERAL DOCTOR DIRECTORY & HELP QUERIES
            # -----------------------------------
            # Doctor directory listing
            if any(phrase in query_lower for phrase in [
                "what doctors are available",
                "which doctors are available",
                "available doctors",
                "show all doctors",
                "list all doctors",
                "list of doctors",
                "who are the doctors",
                "show doctors"
            ]):
                all_docs = self.doctor_agent.get_all_doctors()
                doc_lines = []
                for d in all_docs:
                    doc_lines.append(f"• 🩺 **{d['name']}** — {d['department']} (Consultation Time: {d['available_time']})")

                resp = (
                    "Here are the medical specialists available at our hospital:\n\n"
                    + "\n".join(doc_lines) +
                    "\n\nYou can describe your symptoms, or tell me which doctor you would like to book an appointment with!"
                )
                return {
                    "response": resp,
                    "history": [],
                    "research": "",
                    "activities": ["✔ Doctor Directory Retrieved"],
                }

            # Generic "I need a doctor" without symptoms
            if query_lower in ["i need a doctor", "i want a doctor", "find a doctor", "need doctor", "doctor", "doctor kavali"]:
                all_docs = self.doctor_agent.get_all_doctors()
                lines = [f"• 🩺 **{d['department']}** — {d['name']} ({d['available_time']})" for d in all_docs]
                return {
                    "response": (
                        "I can help you find and book an appointment with the right specialist!\n\n"
                        "Our specialist departments:\n"
                        + "\n".join(lines) +
                        "\n\nPlease describe what symptoms you are experiencing or specify the doctor you'd like to consult."
                    ),
                    "history": [],
                    "research": "",
                    "activities": ["✔ Specialization Catalog Retrieved"],
                }

            # Generic "I want to book an appointment" without doctor / department / symptoms
            generic_booking_phrases = [
                "i want to book an appointment", "i want to book appointment",
                "i need to book an appointment", "i need to book appointment",
                "want to book an appointment", "book an appointment", "book appointment",
                "schedule an appointment", "make an appointment", "need an appointment", "appointment booking"
            ]
            has_specific_doctor = any(d in query_lower for d in DOCTOR_LOOKUP_MAP.keys())
            has_specific_dept = any(dp.lower() in query_lower for dp in VALID_DEPARTMENTS)
            has_saved_doctor = self.shared_memory.get("doctor") or self.shared_memory.get("doctor_id")

            if any(query_lower == p or query_lower == f"{p} please" or query_lower == f"{p} now" for p in generic_booking_phrases) and not (has_specific_doctor or has_specific_dept or has_saved_doctor):
                all_docs = self.doctor_agent.get_all_doctors()
                lines = [f"• 🩺 **{d['department']}** — {d['name']} ({d['available_time']})" for d in all_docs]
                return {
                    "response": (
                        "Sure! I can help you book an appointment. Please select a specialist or describe your symptoms:\n\n"
                        + "\n".join(lines) +
                        "\n\nWhich doctor or department would you like to consult?"
                    ),
                    "history": [],
                    "research": "",
                    "activities": ["✔ Specialist Selection Prompt"],
                }


            # -----------------------------------
            # NORMAL WORKFLOW
            # -----------------------------------
            activities = []
            total_start = time.time()

            # -----------------------------------
            # STEP 1: PLANNING AGENT
            # -----------------------------------

            print("STEP 1: Starting Planning Agent")

            try:

                plan = self.planning_agent.create_plan(query)

                self.logging_agent.log(
                    "Planning Agent",
                    "Workflow Created"
                )

                workflow = plan.get("workflow", [])

                activities.append("✔ Planning Agent Completed")

            except Exception as e:

                print("Planning Agent Error:", str(e))

                self.logging_agent.log(
                    "Planning Agent",
                    f"Planning Failed: {str(e)}",
                    "Failed"
                )

                # Fallback workflow
                workflow = [
                    "Department Detection",
                    "Doctor Search"
                ]

                plan = {
                    "workflow": workflow
                }

                activities.append(
                    "⚠ Planning Agent Failed - Fallback Workflow Used"
                )

            print("\n========== SELECTED WORKFLOW ==========")

            for step in workflow:
                print("→", step)

            print("STEP 1 Finished")

            print("\n========== AI WORKFLOW PLAN ==========")
            print(plan)

            # -----------------------------------
            # STEP 2: DECISION AGENT
            # -----------------------------------

            decision = None

            if "Decision Agent" in workflow:

                print("STEP 2: Starting Decision Agent")

                try:
                    decision = self.decision_agent.analyze(query)

                except Exception as e:
                    print("Decision Agent Error:", e)

                    self.logging_agent.log(
                        "Decision Agent",
                        f"Error: {str(e)}",
                        "Failed"
                    )

                    # Fallback decision
                    decision = "Normal"

                self.logging_agent.log(
                    "Decision Agent",
                    f"Decision: {decision}"
                )

                activities.append(
                    "âœ” Decision Agent Completed"
                )

                print("STEP 2 Finished")
                print("Decision:", decision)

                # -----------------------------------
                # EMERGENCY HANDLING
                # -----------------------------------

                if decision == "Emergency":
                    self.logging_agent.log(
                        "Decision Agent",
                        "Emergency Detected"
                    )
                    activities.append(
                        "🚨 Emergency Detected"
                    )
                    activities.append(
                        "✔ Emergency Triage Protocol Activated"
                    )

                    return {
                        "response": (
                            "🚨 **CRITICAL MEDICAL EMERGENCY DETECTED** 🚨\n\n"
                            "Your reported symptoms indicate a potentially life-threatening or high-risk medical condition requiring **IMMEDIATE EMERGENCY CARE**.\n\n"
                            "⚠️ **IMMEDIATE ACTION REQUIRED:**\n"
                            "• 📞 **Call Emergency Services immediately**: Dial **108** / **112** (India) or **911** (US).\n"
                            "• 🏥 **Go to the Nearest Hospital Emergency Department (ER / Casualty)** immediately.\n"
                            "• 🚫 **Do NOT drive yourself** — have a family member, neighbor drive or wait for an ambulance.\n"
                            "• 🛑 **Stay in a resting seated or elevated position** and remain calm while medical help is on the way."
                        ),
                        "history": [],
                        "research": "",
                        "activities": activities,
                    }


            else:

                print(
                    "STEP 2: Decision Agent not required"
                )

            # -----------------------------------
            # PROCESS QUERY
            # -----------------------------------
            print("ðŸ”¥ PROCESS_QUERY FUNCTION CALLED ðŸ”¥")

            print("\n===== Coordinator Agent Started =====")
            print("User Query:", query)

            # -----------------------------------
            # STEP 3: DEPARTMENT DETECTION
            # -----------------------------------

            department = None

            if "Department Detection" in workflow:

                print(
                    "STEP 3: Starting Department Detection"
                )

                try:
                    department = self.understand_query(query)

                except Exception as e:
                    print("Department Detection Error:", e)

                    self.logging_agent.log(
                        "Department Detection",
                        f"Error: {str(e)}",
                        "Failed"
                    )

                    # Fallback value
                    department = None

                self.logging_agent.log(
                    "Department Detection",
                    department
                )

                activities.append(
                    "âœ” Department Detection Completed"
                )

                print("STEP 3 Finished")
                print(
                    "Detected Department:",
                    department
                )

            else:

                print(
                    "STEP 3: Department Detection not required"
                )

            # -----------------------------------
            # RESEARCH AGENT
            # -----------------------------------

            research = ""

            if "Research Agent" in workflow:

                print("Starting Research Agent")

                try:
                    research = self.research_agent.research(
                        query,
                        department
                    )

                except Exception as e:
                    print("Research Agent Error:", e)

                    self.logging_agent.log(
                        "Research Agent",
                        f"Error: {str(e)}",
                        "Failed"
                    )

                    # Fallback response
                    research = "Medical research is currently unavailable."

                self.logging_agent.log(
                    "Research Agent",
                    "Medical Research Completed"
                )

                activities.append(
                    "âœ” Research Agent Completed"
                )

                print("\n========== RESEARCH AGENT ==========")
                print(research)

            else:

                print("Research Agent not required")

            # -----------------------------------
            # EXTERNAL API
            # -----------------------------------

            external_api_result = None

            if "External API" in workflow:

                print("\n========== EXTERNAL API ==========")

                external_api_result = self.execute_selected_tool(
                    "EXTERNAL_API",
                    query
                )

                self.logging_agent.log(
                    "External API",
                    "External API Request Completed"
                )

                activities.append(
                    "✔ External API Completed"
                )

                print("External API Result:")
                print(external_api_result)

            else:

                print("External API not required")

            # -----------------------------------
            # SAVE USER QUERY TO MEMORY
            # -----------------------------------

            self.shared_memory.save(
                "query",
                query
            )

            if department:
                self.shared_memory.save(
                    "department",
                    department
                )

            self.short_memory.add(
                "User",
                query
            )

            # -----------------------------------
            # VALIDATE DEPARTMENT
            # -----------------------------------

            valid_departments = VALID_DEPARTMENTS

            if "Department Detection" in workflow:
                if department not in valid_departments:
                    # Context fallback from shared memory
                    saved_dept = self.shared_memory.get("department")
                    if saved_dept in valid_departments:
                        department = saved_dept
                    else:
                        saved_doc_id = self.shared_memory.get("doctor_id")
                        if saved_doc_id:
                            d_info = self.doctor_agent.get_doctor(int(saved_doc_id))
                            if d_info:
                                department = d_info["department"]

                if department not in valid_departments:
                    if not any(w in query.lower() for w in ["book", "appointment", "schedule", "history", "yes", "confirm"]):
                        print("Department not recognized:", department)
                        self.short_memory.add("Assistant", "Unable to identify department.")
                        return {
                            "response": (
                                "Sorry, I couldn't determine the correct department. "
                                "Please describe your symptoms in more detail or specify the specialist."
                            ),
                            "history": [],
                            "research": research,
                            "activities": activities,
                        }

            # -----------------------------------
            # DOCTOR SEARCH
            # -----------------------------------

            doctors = []
            doctor = None

            if "Doctor Search" in workflow:

                if not department:

                    print(
                        "Doctor Search requires a department."
                    )

                else:

                    print(
                        "Searching doctors for:",
                        department
                    )

                    try:
                        doctors = self.research_agent.get_doctors(
                            department
                        )

                    except Exception as e:
                        print("Doctor Search Error:", e)

                        self.logging_agent.log(
                            "Doctor Search",
                            f"Error: {str(e)}",
                            "Failed"
                        )

                        # Fallback
                        doctors = []

                    for doctor_item in doctors:

                        print(
                            "Doctor Details:",
                            dict(doctor_item)
                        )

                    # -----------------------------------
                    # NO DOCTOR FOUND
                    # -----------------------------------

                    if not doctors:
                        print("No doctors available for department:", department)
                        self.short_memory.add("Assistant", "No doctors available.")

                        if not department or department == "Unknown" or department not in valid_departments:
                            all_docs = self.doctor_agent.get_all_doctors()
                            lines = [f"• 🩺 **{d['department']}** — {d['name']} ({d['available_time']})" for d in all_docs]
                            return {
                                "response": (
                                    "Sure! I can help you find and book an appointment with a specialist. "
                                    "Please select one of our available departments or doctors:\n\n"
                                    + "\n".join(lines) +
                                    "\n\nYou can also describe your symptoms, and I will recommend the right specialist."
                                ),
                                "history": [],
                                "research": research,
                                "activities": activities,
                            }

                        return {
                            "response": (
                                f"Sorry, no doctors are currently available in {department}."
                            ),
                            "history": [],
                            "research": research,
                            "activities": activities,
                        }


                    # -----------------------------------
                    # DOCTOR RECOMMENDATION
                    # -----------------------------------

                    doctor = self.doctor_agent.recommend_doctor(
                        doctors
                    )

                    if doctor:
                        doctor = dict(doctor)

                    self.logging_agent.log(
                        "Doctor Agent",
                        f"Recommended {doctor['name']}"
                    )

                    activities.append(
                        "✔ Doctor Recommendation Completed"
                    )

                    print("\n========== DOCTOR AGENT ==========")

                    print(
                        "Recommended:",
                        doctor["name"]
                    )

                    print(
                        "Selected Doctor:",
                        doctor["name"]
                    )

            else:

                print(
                    "Doctor Search not required in workflow"
                )
                if department and department in valid_departments and not doctor:
                    try:
                        dep_docs = self.research_agent.get_doctors(department)
                        if dep_docs:
                            doctor = dict(self.doctor_agent.recommend_doctor(dep_docs))
                    except Exception as doc_err:
                        print("Fallback Doctor Search Error:", doc_err)

            if not research and department and department in valid_departments:
                research = self.research_agent._generate_clinical_fallback(query, department)

            # -----------------------------------
            # HISTORY AGENT
            # -----------------------------------

            history = []

            if "History Agent" in workflow:

                patient_name = self.shared_memory.get(
                    "patient_name"
                )

                print("\n========== HISTORY AGENT ==========")

                if patient_name:

                    history = self.history_agent.get_patient_history(
                        patient_name
                    )

                    if history:

                        print("Previous Appointments:")

                        history_response = (
                            f"Here are the previous appointments for "
                            f"{patient_name}:\n\n"
                        )

                        for record in history:

                            appointment_details = (
                                f"{record['appointment_date']} | "
                                f"{record['slot_time']} | "
                                f"{record['doctor_name']} | "
                                f"{record['department']}"
                            )

                            print(appointment_details)

                            history_response += (
                                appointment_details + "\n"
                            )

                    else:

                        print("No previous appointments found.")

                        history_response = (
                            f"No previous appointments were found "
                            f"for {patient_name}."
                        )

                else:

                    print("No patient selected yet.")

                    self.conversation_state["pending_action"] = (
                        "WAITING_FOR_HISTORY_PATIENT_NAME"
                    )

                    return {
                        "response": (
                            "Please provide your full name so I can "
                            "check your previous appointments."
                        ),
                        "history": [],
                        "research": research,
                        "activities": activities + [
                            "â�³ Waiting for Patient Name for History"
                        ],
                    }

                self.logging_agent.log(
                    "History Agent",
                    "Patient History Checked"
                )

                activities.append(
                    "âœ” History Retrieved"
                )

            else:

                print(
                    "History Agent not required"
                )

            # -----------------------------------
            # SAVE DOCTOR INFORMATION
            # -----------------------------------

            if doctor:

                self.shared_memory.save(
                    "doctor",
                    doctor["name"]
                )

                self.shared_memory.save(
                    "department",
                    doctor["department"]
                )

                self.shared_memory.save(
                    "available_time",
                    doctor["available_time"]
                )

                self.short_memory.add(
                    "Assistant",
                    f"Recommended {doctor['name']}"
                )

            # -----------------------------------
            # MEMORY DEBUG
            # -----------------------------------
            print("\n========== SHARED MEMORY ==========")
            print(
                self.shared_memory.get_all()
            )

            print("\n========== SHORT TERM MEMORY ==========")
            print(
                self.short_memory.history()
            )

            # -----------------------------------
            # ANALYSIS AGENT
            # -----------------------------------
            if "Analysis Agent" in workflow:

                print("\n========== ANALYSIS AGENT ==========")

                try:
                    analysis_data = self.analysis_agent.synthesize_decision(
                        query=query,
                        department=department or "General",
                        doctors=doctors if ('doctors' in locals() and doctors) else [],
                        research_summary=research if ('research' in locals() and research) else None
                    )

                except Exception as e:

                    print("Analysis Agent Error:", e)

                    self.logging_agent.log(
                        "Analysis Agent",
                        f"Error: {str(e)}",
                        "Failed"
                    )

                    # Fallback value
                    analysis_data = {
                        "status": "unavailable",
                        "message": "Decision analysis is currently unavailable."
                    }

                    activities.append("❌ Analysis Agent Failed")

                else:

                    self.logging_agent.log(
                        "Analysis Agent",
                        "Decision Analysis Completed"
                    )

                    activities.append("✔ Analysis Agent Completed")

                self.shared_memory.save(
                    "analysis",
                    analysis_data
                )

                print("Analysis Result:", analysis_data)

            # -----------------------------------
            # APPOINTMENT BOOKING
            # -----------------------------------
            if "Appointment Booking" in workflow:

                print("\n===== APPOINTMENT BOOKING WORKFLOW =====")

                if doctor:
                    doctor = dict(doctor)
                else:
                    saved_doc_id = self.shared_memory.get("doctor_id")
                    saved_doc_name = self.shared_memory.get("doctor")
                    if saved_doc_id:
                        d_raw = self.doctor_agent.get_doctor(int(saved_doc_id))
                        doctor = dict(d_raw) if d_raw else None
                    elif saved_doc_name:
                        for d in self.doctor_agent.get_all_doctors():
                            if d["name"].lower() in str(saved_doc_name).lower():
                                doctor = dict(d)
                                break
                    elif department and department in valid_departments:
                        docs = self.doctor_agent.find_doctor_by_department(department)
                        if docs:
                            doctor = dict(docs[0])
                    else:
                        all_docs = self.doctor_agent.get_all_doctors()
                        if all_docs:
                            doctor = dict(all_docs[0])

                if not doctor:
                    return {
                        "response": (
                            "Sorry, I could not find an available doctor for "
                            "your appointment. Please specify the doctor or department."
                        ),
                        "history": history,
                        "research": research,
                        "activities": activities,
                    }

                # -----------------------------------
                # EXTRACT DETAILS FROM USER QUERY
                # -----------------------------------
                from datetime import datetime, timedelta
                import re

                details = self.extract_booking_details(query)

                appointment_date = details.get("date")
                if not appointment_date or appointment_date == "UNKNOWN":
                    appointment_date = (
                        datetime.now() + timedelta(days=1)
                    ).strftime("%Y-%m-%d")

                patient_name = details.get("patient_name")
                phone = details.get("phone")
                slot_time = details.get("slot_time")

                # Check if query has time like "11:00 AM" or "10:00"
                if not slot_time or slot_time == "UNKNOWN":
                    time_match = re.search(r'\b(\d{1,2}(?::\d{2})?\s*(?:AM|PM))\b', query, re.IGNORECASE)
                    if time_match:
                        raw_t = time_match.group(1).upper()
                        if ":" not in raw_t:
                            parts = raw_t.split()
                            raw_t = f"{parts[0]}:00 {parts[1]}"
                        slot_time = raw_t
                    else:
                        slot_time = "UNKNOWN"

                pending_booking = {
                    "doctor_id": doctor["id"],
                    "doctor_name": doctor["name"],
                    "department": doctor["department"],
                    "available_time": doctor["available_time"],
                    "date": appointment_date,
                    "slot_time": slot_time,
                }

                if patient_name and patient_name != "UNKNOWN":
                    pending_booking["patient_name"] = patient_name
                    self.shared_memory.save("patient_name", patient_name)
                if phone and phone != "UNKNOWN":
                    pending_booking["phone"] = phone
                    self.shared_memory.save("phone", phone)

                # -----------------------------------
                # CHECK IF ALL REQUIRED DETAILS ARE ALREADY PROVIDED
                # -----------------------------------
                if (
                    patient_name
                    and patient_name != "UNKNOWN"
                    and phone
                    and phone != "UNKNOWN"
                    and slot_time
                    and slot_time != "UNKNOWN"
                ):
                    print(
                        "\nAll booking details provided in single request. Completing booking..."
                    )
                    self.logging_agent.log(
                        "Coordinator", "Single Step Booking Initiated"
                    )
                    try:
                        return self._complete_pending_booking(
                            pending_booking
                        )

                    except Exception as e:
                        print("Appointment Booking Error:", e)

                        self.logging_agent.log(
                            "Appointment Booking",
                            f"Error: {str(e)}",
                            "Failed"
                        )

                        activities.append(
                            "❌ Appointment Booking Failed"
                        )

                        return {
                            "response": (
                                "Sorry, something went wrong while booking "
                                "your appointment. Please try again."
                            ),
                            "history": history,
                            "research": research,
                            "activities": activities,
                        }

                # -----------------------------------
                # ASK FOR MISSING DETAILS CONTEXTUALLY
                # -----------------------------------
                # If patient name is missing
                if not patient_name or patient_name == "UNKNOWN":
                    self.conversation_state["pending_action"] = (
                        "WAITING_FOR_PATIENT_NAME"
                    )
                    self.conversation_state["pending_booking"] = pending_booking
                    self.logging_agent.log(
                        "Coordinator", "Waiting for Patient Name"
                    )
                    activities.append("⏳ Waiting for Patient Details")
                    time_text = f"at {slot_time}" if slot_time != "UNKNOWN" else f"at {doctor['available_time']}"
                    return {
                        "response": (
                            f"I have selected {doctor['name']} ({doctor['department']}) for {appointment_date} {time_text}.\n\n"
                            f"Please provide your full name and 10-digit phone number to confirm your booking."
                        ),
                        "history": history,
                        "research": research,
                        "activities": activities,
                    }

                # If phone is missing
                if not phone or phone == "UNKNOWN":
                    self.conversation_state["pending_action"] = (
                        "WAITING_FOR_PHONE"
                    )
                    self.conversation_state["pending_booking"] = pending_booking
                    self.logging_agent.log(
                        "Coordinator", "Waiting for Phone Number"
                    )
                    activities.append("⏳ Waiting for Phone Number")
                    return {
                        "response": (
                            f"Thank you, {patient_name}. Please provide your "
                            f"10-digit phone number to complete the booking."
                        ),
                        "history": history,
                        "research": research,
                        "activities": activities,
                    }

                # If slot_time is missing
                if not slot_time or slot_time == "UNKNOWN":
                    self.conversation_state["pending_action"] = (
                        "WAITING_FOR_TIME"
                    )
                    self.conversation_state["pending_booking"] = pending_booking
                    self.logging_agent.log(
                        "Coordinator", "Waiting for Appointment Time"
                    )
                    activities.append("â�³ Waiting for Appointment Time")
                    return {
                        "response": (
                            f"Thank you. Please provide your preferred "
                            f"appointment time for {appointment_date}.\n\n"
                            f"For example: 10:00 AM"
                        ),
                        "history": history,
                        "research": research,
                        "activities": activities,
                    }

            # -----------------------------------
            # NORMAL DOCTOR RECOMMENDATION & FINAL RESPONSE
            # -----------------------------------

            # TOTAL EXECUTION TIME
            print(
                f"\nTOTAL EXECUTION TIME: "
                f"{time.time() - total_start:.2f} seconds"
            )

            # LOG COORDINATOR COMPLETION
            self.logging_agent.log(
                "Coordinator",
                "Workflow Completed"
            )

            # Generate final response
            if history_response:
                response = history_response

            elif doctor:
                # Determine if user is describing medical symptoms vs directly requesting a doctor/specialist
                symptom_indicators = [
                    "pain", "ache", "noppi", "fever", "jwaram", "cough", "daggu", "rash", "acne", "pimple",
                    "itching", "duradha", "dizziness", "thala thiragadam", "thalanoppi", "migraine",
                    "vomiting", "vankulu", "nausea", "manta", "acidity", "gas", "aayasam", "breathless",
                    "wheezing", "swasa", "seizure", "tingling", "thimmarulu", "swelling", "bleeding",
                    "cramps", "infection", "chills", "cold", "neerasam", "weakness", "symptom", "causes",
                    "suffering", "problem", "hurts", "sore", "irritation", "burning"
                ]
                has_symptom_word = any(s in query_lower for s in symptom_indicators)
                is_direct_doc_request = any(
                    phrase in query_lower for phrase in [
                        "i need a", "i want a", "i need an", "i want an", "i want to see", "i want to consult",
                        "show me a", "show me an", "find a", "find an", "looking for a", "looking for an",
                        "doctor kavali", "specialist kavali", "doctor evaru", "consult a", "consult an",
                        "show doctors", "available doctor"
                    ]
                ) and not any(s in query_lower for s in ["because", "due to", "having", "suffering", "severe", "pain", "fever", "rash", "noppi", "manta"])

                has_clinical_research = ("Research Agent" in workflow or has_symptom_word) and not is_direct_doc_request

                causes_text = ""
                if has_clinical_research:
                    if research and "Possible Causes:" in research:
                        causes_text = research.strip() + "\n\n"
                    elif research and research.strip():
                        causes_text = f"Possible Causes:\n{research.strip()}\n\n"
                    else:
                        fallback_research = self.research_agent._generate_clinical_fallback(query, department)
                        causes_text = fallback_research.strip() + "\n\n"

                lead_text = "Based on your symptoms, here is our recommended specialist:" if has_clinical_research else f"Here is the specialist for **{doctor['department']}**:"

                response = (
                    f"{causes_text}"
                    f"{lead_text}\n"
                    f"• 🩺 **{doctor['name']}** ({doctor['department']})\n"
                    f"• ⏰ Available Consultation Time: {doctor['available_time']}\n\n"
                    f"📅 Would you like to book an appointment with {doctor['name']}? "
                    f"Please provide your Name and 10-digit Phone Number (e.g. 'Book for Yaswanth, phone 9876543210' or simply reply with your details) to schedule your consultation."
                )


            elif department:

                response = (
                    f"Based on your symptoms, the recommended department is "
                    f"{department}."
                )

            else:

                response = "Your request has been processed."

            return {
                "response": response,
                "history": history,
                "research": research,
                "activities": activities,
            }
        except Exception as e:

            print("\n========== PROCESS QUERY ERROR ==========")
            print("Error:", str(e))

            # Error ni logging agent lo save cheyyadam
            try:
                self.logging_agent.log(
                    "Coordinator Agent",
                    f"Process Query Error: {str(e)}",
                    "Failed"
                )
            except Exception as log_error:
                print("Logging Error:", str(log_error))

            return {
                "response": (
                    "Sorry, something went wrong while processing your request. "
                    "Please try again."
                ),
                "history": [],
                "research": "",
                "activities": [
                    "❌ Workflow Error",
                    "⚠ Error handled safely"
                ],
            }

    # ------------------------------------
    # Complete Pending Booking Helper
    # ------------------------------------
    def _complete_pending_booking(self, pending_booking):
        patient_name = pending_booking.get("patient_name")
        phone = pending_booking.get("phone")
        doctor_id = int(pending_booking.get("doctor_id", 1))
        date = pending_booking.get("date")
        slot_time = pending_booking.get("slot_time")

        result = self.book_appointment(
            patient_name=patient_name,
            phone=phone,
            doctor_id=doctor_id,
            date=date,
            slot_time=slot_time,
        )

        print("\n========== PENDING BOOKING RESULT ==========")
        print(result)

        if result.get("success"):
            self.conversation_state.clear()
            self.shared_memory.delete("pending_booking")
            doctor_name = result.get("doctor_name", pending_booking.get("doctor_name", "the doctor"))
            department = pending_booking.get("department", "Specialist")

            print("\n========== CONVERSATION STATE CLEARED ==========")

            return {
                "response": (
                    f"Your appointment has been successfully booked with "
                    f"{doctor_name} for {date} at {slot_time}.\n\n"
                    f"• 👨‍⚕️ Doctor: {doctor_name} ({department})\n"
                    f"• 📅 Date: {date}\n"
                    f"• ⏰ Slot Time: {slot_time}\n"
                    f"• 👤 Patient: {patient_name}\n"
                    f"• 📞 Phone: {phone}\n\n"
                    f"A confirmation notification has been sent."
                ),
                "history": [],
                "research": "",
                "activities": [
                    "✔ Appointment Booking Completed",
                    "✔ Notification Sent",
                    "✔ Conversation State Cleared",
                ],
            }

        alternative_slots = result.get("alternative_slots", [])
        if not alternative_slots:
            alt_res = self.appointment_agent.find_alternative_slots(doctor_id, date)
            alternative_slots = alt_res.get("alternative_slots", [])

        if alternative_slots:
            self.conversation_state["pending_action"] = (
                "WAITING_FOR_ALTERNATIVE_SLOT"
            )
            self.conversation_state["pending_booking"] = {
                **pending_booking,
                "alternative_slots": alternative_slots,
            }
            self.shared_memory.save(
                "pending_booking", self.conversation_state["pending_booking"]
            )

            print("\n========== WAITING FOR ALTERNATIVE SLOT ==========")

            doctor_name = pending_booking.get("doctor_name", "the doctor")
            slot_list_str = "\n".join(f"• ⏰ **{slot['slot_time']}**" for slot in alternative_slots)

            return {
                "response": (
                    f"⚠️ The selected time **{slot_time}** on **{date}** is unavailable.\n\n"
                    f"Please choose one of these available slots for **{doctor_name}**:\n"
                    f"{slot_list_str}\n\n"
                    f"Please reply with your preferred slot time (e.g. '{alternative_slots[0]['slot_time']}') to complete your booking."
                ),
                "history": [],
                "research": "",
                "activities": ["✔ Alternative Slots Provided"],
            }

        self.conversation_state.clear()
        self.shared_memory.delete("pending_booking")

        doctor_name = pending_booking.get("doctor_name", "the doctor")
        msg = result.get("message", "")
        if "already booked" in msg.lower() or "unavailable" in msg.lower():
            final_msg = f"⚠️ The selected slot {slot_time} on {date} is unavailable. No other slots are remaining for {doctor_name} on {date}. Please choose another date or doctor."
        else:
            final_msg = msg or f"⚠️ The selected appointment time {slot_time} on {date} could not be booked. Please select another date."

        return {
            "response": final_msg,
            "history": [],
            "research": "",
            "activities": ["❌ Appointment Booking Failed"],
        }

    # ------------------------------------
    # Handle Pending Action
    # ------------------------------------
    def handle_pending_action(self, query):
        print("\n========== HANDLE PENDING ACTION ==========")

        pending_action = self.conversation_state.get("pending_action")
        pending_booking = self.conversation_state.get("pending_booking", {})

        print("Pending Action:", pending_action)
        print("Pending Booking:", pending_booking)
        print("User Response:", query)

        query_strip = query.strip()
        query_lower = query_strip.lower()

        # =========================================
        # 0. CHECK FOR CANCEL DETAILS OR CANCELLATION
        # =========================================
        if pending_action == "WAITING_FOR_CANCEL_DETAILS":
            import re
            phone_match = re.search(r'\b[6-9]\d{9}\b', query)
            phone = phone_match.group() if phone_match else None
            id_match = re.search(r'(?:appointment|id|#)?\s*(\d+)', query_lower)
            appt_id = int(id_match.group(1)) if id_match and not phone else None
            patient_name = query_strip if not phone and not appt_id else None

            cancel_res = self.appointment_agent.cancel_appointment(
                appointment_id=appt_id,
                patient_name=patient_name,
                phone=phone
            )
            self.conversation_state.clear()
            if cancel_res.get("success"):
                self.logging_agent.log("Appointment Agent", "Appointment Cancelled", "Success")
                return {
                    "response": f"✔ **Appointment Cancelled Successfully**\n\n{cancel_res.get('message')}\n\nYour consultation slot has been released.",
                    "history": [],
                    "research": "",
                    "activities": ["✔ Appointment Cancelled", "✔ Slot Released"],
                }
            else:
                return {
                    "response": f"⚠️ {cancel_res.get('message', 'No matching appointment found to cancel.')}\n\nPlease check your registered details and try again.",
                    "history": [],
                    "research": "",
                    "activities": ["❌ Cancellation Failed"],
                }

        if any(
            cw in query_lower
            for cw in [

                "cancel",
                "cancel it",
                "cancel the booking",
                "cancel the appointment",
                "stop",
                "nevermind",
                "no thanks",
            ]
        ):
            self.conversation_state.clear()
            self.shared_memory.delete("pending_booking")
            return {
                "response": "Your pending appointment request has been cancelled.",
                "history": [],
                "research": "",
                "activities": [
                    "â�Œ Booking Cancelled",
                    "âœ” Conversation State Cleared",
                ],
            }

        # =========================================
        # CHECK FOR DOCTOR OR DATE CHANGE IN QUERY
        # =========================================
        doctor_map = DOCTOR_LOOKUP_MAP


        for doc_key, doc_info in doctor_map.items():
            if doc_key in query_lower:
                pending_booking["doctor_id"] = doc_info[0]
                pending_booking["doctor_name"] = doc_info[1]
                pending_booking["department"] = doc_info[2]
                print(f"Doctor changed to {doc_info[1]}")
                break

        # Check for date change
        import re
        from datetime import datetime, timedelta

        if "tomorrow" in query_lower:
            pending_booking["date"] = (
                datetime.now() + timedelta(days=1)
            ).strftime("%Y-%m-%d")
        else:
            date_match = re.search(
                r'\b(January|February|March|April|May|June|July|August|September|October|November|December)\s+(\d{1,2})\b',
                query,
                re.IGNORECASE,
            )
            if date_match:
                try:
                    dt = datetime.strptime(
                        f"{date_match.group(1)} {date_match.group(2)} 2026",
                        "%B %d %Y",
                    )
                    pending_booking["date"] = dt.strftime("%Y-%m-%d")
                except Exception:
                    pass

        # =========================================
        # 1. WAITING FOR PATIENT NAME
        # =========================================

        if pending_action == "WAITING_FOR_PATIENT_NAME":

            # Check if user provided phone along with patient name
            phone_match = re.search(r'\b[6-9]\d{9}\b', query_strip)

            if phone_match:
                phone_val = phone_match.group(0)
                pending_booking["phone"] = phone_val
                self.shared_memory.save("phone", phone_val)

                name_cand = query_strip
                name_cand = re.sub(r'\b(?:phone|mobile|number|ph)\s*[:\-]?\s*[6-9]\d{9}\b', '', name_cand, flags=re.IGNORECASE)
                name_cand = re.sub(r'\b[6-9]\d{9}\b', '', name_cand)
                name_cand = re.sub(r'^(?:na\s+peru|naa\s+peru|my\s+name\s+is|i\s+am|i\s+want\s+to\s+book\s+(?:it\s+)?(?:for\s+)?|book\s+for|for)\s*', '', name_cand, flags=re.IGNORECASE)
                name_cand = re.sub(r'\b(?:phone|mobile|number|ph)\b', '', name_cand, flags=re.IGNORECASE)
                patient_name = name_cand.strip(" ,.-")
            else:
                name_cand = query_strip
                name_cand = re.sub(r'^(?:na\s+peru|naa\s+peru|my\s+name\s+is|i\s+am|i\s+want\s+to\s+book\s+(?:it\s+)?(?:for\s+)?|book\s+for|for)\s*', '', name_cand, flags=re.IGNORECASE)
                patient_name = name_cand.strip(" ,.-")

            # Validate patient name
            if not patient_name:
                return {
                    "response": "Please provide your full name.",
                    "history": [],
                    "research": "",
                    "activities": ["⏳ Waiting for Patient Name"],
                }

            # Save patient name
            pending_booking["patient_name"] = patient_name
            self.shared_memory.save("patient_name", patient_name)
            print("\nPatient Name Received:", patient_name)

            # If phone is still missing
            if not pending_booking.get("phone") or pending_booking.get("phone") == "UNKNOWN":
                self.conversation_state["pending_action"] = "WAITING_FOR_PHONE"
                self.conversation_state["pending_booking"] = pending_booking

                return {
                    "response": (
                        f"Thank you, {patient_name}. Please provide your "
                        f"10-digit phone number to complete your booking."
                    ),
                    "history": [],
                    "research": "",
                    "activities": [
                        "✔ Patient Name Received",
                        "⏳ Waiting for Phone Number",
                    ],
                }

            # If slot time is missing, ask for preferred appointment time
            if not pending_booking.get("slot_time") or pending_booking.get("slot_time") == "UNKNOWN":
                self.conversation_state["pending_action"] = "WAITING_FOR_TIME"
                self.conversation_state["pending_booking"] = pending_booking
                return {
                    "response": (
                        f"Thank you, {patient_name}. Please provide your preferred "
                        f"appointment time for {pending_booking['date']}.\n\n"
                        f"For example: {pending_booking.get('available_time', '10:00 AM')}"
                    ),
                    "history": [],
                    "research": "",
                    "activities": [
                        "✔ Patient Name and Phone Received",
                        "⏳ Waiting for Appointment Time",
                    ],
                }

            # Complete booking
            return self._complete_pending_booking(pending_booking)

        # =========================================
        # 2. WAITING FOR PHONE
        # =========================================

        elif pending_action == "WAITING_FOR_PHONE":

            phone_match = re.search(r'\b\d{10}\b', query_strip)

            if not phone_match:

                return {
                    "response": (
                        "Please provide a valid 10-digit "
                        "phone number."
                    ),
                    "history": [],
                    "research": "",
                    "activities": [
                        "â�³ Waiting for Valid Phone Number"
                    ],
                }

            phone = phone_match.group(0)

            # Save phone number
            pending_booking["phone"] = phone

            self.shared_memory.save(
                "phone",
                phone
            )
            # -------------------------------------------------
            # Extract patient name if user provided:
            # "Ravi Kumar, phone 9999999999"
            # "book it for Ravi Kumar, phone 9999999999"
            # -------------------------------------------------

            name_part = re.sub(
                r'\b(?:phone|mobile|number|ph)\s*[:\-]?\s*\d{10}\b',
                '',
                query_strip,
                flags=re.IGNORECASE
            )

            name_part = re.sub(
                r'\b[6-9]\d{9}\b',
                '',
                name_part
            )

            name_part = re.sub(
                r'\b(?:i want to book it for|book it for|book for|for)\b',
                '',
                name_part,
                flags=re.IGNORECASE
            )

            name_part = name_part.strip(" ,.-")

            if name_part:
                pending_booking["patient_name"] = name_part
                self.shared_memory.save("patient_name", name_part)

                print("Patient Name Received:", name_part)

            print("\nPhone Received:", phone)

            if not pending_booking.get("slot_time") or pending_booking.get("slot_time") == "UNKNOWN":
                self.conversation_state["pending_action"] = "WAITING_FOR_TIME"
                self.conversation_state["pending_booking"] = pending_booking

                return {
                    "response": (
                        f"Thank you. Please provide your preferred "
                        f"appointment time for {pending_booking['date']}.\n\n"
                        f"For example: 10:00 AM"
                    ),
                    "history": [],
                    "research": "",
                    "activities": [
                        "âœ” Phone Number Received",
                        "â�³ Waiting for Appointment Time",
                    ],
                }
            else:
                return self._complete_pending_booking(pending_booking)

        # =========================================
        # 3. WAITING FOR TIME
        # =========================================

        elif pending_action == "WAITING_FOR_TIME":

            time_match = re.search(
                r'\b(\d{1,2}:\d{2}\s*(?:AM|PM))\b',
                query_strip,
                re.IGNORECASE,
            )

            if not time_match:
                time_match2 = re.search(
                    r'\b(\d{1,2}\s*(?:AM|PM))\b',
                    query_strip,
                    re.IGNORECASE,
                )
                if time_match2:
                    parts = time_match2.group(1).upper().split()
                    slot_time = f"{parts[0]}:00 {parts[1]}"
                else:
                    return {
                        "response": (
                            "Please provide a valid appointment time, "
                            "for example 10:00 AM."
                        ),
                        "history": [],
                        "research": "",
                        "activities": [
                            "â�³ Waiting for Appointment Time"
                        ],
                    }
            else:
                slot_time = time_match.group(1).upper()

            print("Time received:", slot_time)
            pending_booking["slot_time"] = slot_time

            return self._complete_pending_booking(pending_booking)

        # =========================================
        # 4. WAITING FOR ALTERNATIVE SLOT
        # =========================================

        elif pending_action == "WAITING_FOR_ALTERNATIVE_SLOT":

            alternative_slots = pending_booking.get(
                "alternative_slots",
                [],
            )

            selected_slot = None

            # 1. Match exact/partial slot time in query
            for slot in alternative_slots:
                s_time = slot["slot_time"].lower()
                s_time_no_meridiem = s_time.replace("am", "").replace("pm", "").strip()
                if s_time in query_lower or (len(s_time_no_meridiem) >= 3 and s_time_no_meridiem in query_lower):
                    selected_slot = slot
                    break

            # 2. Match positional phrases: "first", "1", "second", "2", "book that one", "yes", "first slot", "second slot"
            if not selected_slot and alternative_slots:
                if any(
                    w in query_lower
                    for w in [
                        "first",
                        "1st",
                        "1",
                        "book that one",
                        "book that",
                        "that one",
                        "yes",
                        "sure",
                        "ok",
                    ]
                ):
                    selected_slot = alternative_slots[0]
                elif (
                    any(w in query_lower for w in ["second", "2nd", "2"])
                    and len(alternative_slots) > 1
                ):
                    selected_slot = alternative_slots[1]
                elif (
                    any(w in query_lower for w in ["third", "3rd", "3"])
                    and len(alternative_slots) > 2
                ):
                    selected_slot = alternative_slots[2]

            # 3. Check if user provided another valid time
            if not selected_slot:
                time_match = re.search(
                    r'\b(\d{1,2}:\d{2}\s*(?:AM|PM))\b',
                    query_strip,
                    re.IGNORECASE,
                )
                if time_match:
                    slot_time = time_match.group(1).upper()
                    pending_booking["slot_time"] = slot_time
                    return self._complete_pending_booking(pending_booking)

                doctor_name = pending_booking.get("doctor_name", "the doctor")
                return {
                    "response": (
                        f"Please choose one of the available slots for {doctor_name}: "
                        + ", ".join(
                            slot["slot_time"] for slot in alternative_slots
                        )
                    ),
                    "history": [],
                    "research": "",
                    "activities": [
                        "â�³ Waiting for Alternative Slot"
                    ],
                }

            print(
                "\nSelected Alternative Slot:",
                selected_slot,
            )

            pending_booking["slot_time"] = selected_slot["slot_time"]
            return self._complete_pending_booking(pending_booking)

        # =========================================
        # 5. WAITING FOR HISTORY PATIENT NAME
        # =========================================

        elif pending_action == "WAITING_FOR_HISTORY_PATIENT_NAME":

            patient_name = query_strip

            if not patient_name:

                return {
                    "response": (
                        "Please provide your full name."
                    ),
                    "history": [],
                    "research": "",
                    "activities": [
                        "â�³ Waiting for Patient Name"
                    ],
                }

            print(
                "\n========== HISTORY AGENT =========="
            )

            print(
                "Searching history for:",
                patient_name
            )

            # Save patient name
            self.shared_memory.save(
                "patient_name",
                patient_name
            )

            # Get patient history
            try:
                history = self.history_agent.get_patient_history(
                    patient_name
                )

            except Exception as e:
                print("History Agent Error:", e)

                self.logging_agent.log(
                    "History Agent",
                    f"Error: {str(e)}",
                    "Failed"
                )

                # Fallback
                history = []

            # Clear conversation state
            self.conversation_state.clear()

            if history:

                history_text = (
                    f"Previous appointments for {patient_name}:\n\n"
                )

                for record in history:

                    history_text += (
                        f"ðŸ“… Date: {record['appointment_date']}\n"
                        f"ðŸ‘¨â€�âš•ï¸� Doctor: {record['doctor_name']}\n"
                        f"ðŸ�¥ Department: {record['department']}\n"
                        f"ðŸ•’ Time: {record['slot_time']}\n\n"
                    )

                return {
                    "response": history_text,
                    "history": history,
                    "research": "",
                    "activities": [
                        "âœ” Patient Name Received",
                        "âœ” History Retrieved",
                        "âœ” Conversation State Cleared",
                    ],
                }

            return {
                "response": (
                    f"No previous appointments were found "
                    f"for {patient_name}."
                ),
                "history": [],
                "research": "",
                "activities": [
                    "âœ” Patient Name Received",
                    "âœ” History Checked",
                    "âœ” Conversation State Cleared",
                ],
            }

        # =========================================
        # UNKNOWN STATE
        # =========================================

        self.conversation_state.clear()

        return {
            "response": (
                "I couldn't continue the previous appointment request. "
                "Please provide the appointment details again."
            ),
            "history": [],
            "research": "",
            "activities": [],
        }

    # ------------------------------------
    # Find Doctor
    # ------------------------------------
    def find_doctor(self, department):
        return self.research_agent.get_doctors(department)

    # ------------------------------------
    # Book Appointment
    # ------------------------------------
    def book_appointment(self, patient_name, phone, doctor_id, date, slot_time):

        # -----------------------------------------
        # STEP 1: Retrieve Long-Term Memory
        # -----------------------------------------

        history = self.get_long_term_context(
            patient_name=patient_name,
            phone=phone
        )

        self.shared_memory.save(
            "patient_history",
            history
        )

        # -----------------------------------------
        # STEP 2: Attempt appointment booking
        # -----------------------------------------

        result = self.appointment_agent.book_appointment(
            patient_name=patient_name,
            phone=phone,
            doctor_id=doctor_id,
            date=date,
            slot_time=slot_time,
        )

        print("\n========== APPOINTMENT RESULT ==========")
        print(result)

        # STEP 3: Stop if booking failed

        if not result.get("success"):
            return result

        # -----------------------------------------
        # STEP 4: Save booking details in memory
        # -----------------------------------------

        self.shared_memory.save("patient_name", patient_name)
        self.shared_memory.save("phone", phone)
        self.shared_memory.save("appointment_date", date)
        self.shared_memory.save("doctor_id", doctor_id)
        self.shared_memory.save("slot_time", slot_time)

        self.short_memory.add(
            "Assistant",
            f"Appointment booked successfully for {patient_name}."
        )

        # -----------------------------------------
        # STEP 5: Get doctor details
        # -----------------------------------------

        doctor = self.doctor_agent.get_doctor(doctor_id)

        if doctor:
            doctor_name = doctor["name"]
        else:
            doctor_name = "Doctor"

        # -----------------------------------------
        # STEP 6: Send notification
        # -----------------------------------------

        confirmation = self.send_confirmation(
            patient_name=patient_name,
            doctor_name=doctor_name,
            date=date,
            time=slot_time,
        )

        print("\n========== NOTIFICATION RESULT ==========")
        print(confirmation)

        # -----------------------------------------
        # STEP 7: Return complete result
        # -----------------------------------------

        return {
            **result,
            "doctor_name": doctor_name,
            "confirmation": confirmation
        }

    # ------------------------------------
    # Send Email Confirmation
    # ------------------------------------
    def send_confirmation(self, patient_name, doctor_name, date, time):

        self.short_memory.add("Assistant", "Confirmation email sent.")

        return self.notification_agent.send_confirmation(
            patient_name, doctor_name, date, time
        )

    # ------------------------------------
    # Get Patient History
    # ------------------------------------
    def get_patient_history(self, patient_name):
        history = self.history_agent.get_patient_history(patient_name)
        return history
    # ------------------------------------
    # Intelligent Tool Selection
    # ------------------------------------
    def select_tool(self, query):

        q = query.lower().strip()

        # --------------------------------
        # Local Tool Detection
        # --------------------------------

        # Emergency
        if any(
            word in q
            for word in [
                "severe chest pain",
                "difficulty breathing",
                "can't breathe",
                "cannot breathe",
                "unconscious",
                "heavy bleeding",
                "stroke",
            ]
        ):
            tool = "EMERGENCY"
            print("ðŸ¤– Local Intelligent Tool Selection:", tool)
            return tool

        # Appointment Booking
        if any(
            word in q
            for word in [
                "book appointment",
                "book an appointment",
                "book doctor",
                "book dr",
                "schedule appointment",
                "schedule a doctor",
                "make an appointment",
            ]
        ):
            tool = "APPOINTMENT_BOOKING"
            print("ðŸ¤– Local Intelligent Tool Selection:", tool)
            return tool

        # Appointment Availability
        if any(
            word in q
            for word in [
                "available",
                "availability",
                "free slot",
                "free appointment",
                "is dr",
                "is doctor",
            ]
        ) and any(
            word in q
            for word in ["tomorrow", "today", "appointment", "slot", "dr ", "doctor"]
        ):
            tool = "APPOINTMENT_AVAILABILITY"
            print("ðŸ¤– Local Intelligent Tool Selection:", tool)
            return tool

        # Patient History
        if any(
            phrase in q
            for phrase in [
                "previous appointments",
                "past appointments",
                "appointment history",
                "my history",
                "previous visits",
                "past visits",
            ]
        ):
            tool = "PATIENT_HISTORY"
            print("ðŸ¤– Local Intelligent Tool Selection:", tool)
            return tool

        # Medical Research
        if any(
            phrase in q
            for phrase in [
                "what are the symptoms",
                "symptoms of",
                "causes of",
                "what causes",
                "medical information",
                "tell me about",
                "what is",
            ]
        ):
            tool = "MEDICAL_RESEARCH"
            print("ðŸ¤– Local Intelligent Tool Selection:", tool)
            return tool

        # Doctor Search
        if any(
            phrase in q
            for phrase in [
                "need a doctor",
                "need a cardiologist",
                "need a dermatologist",
                "need a neurologist",
                "find a doctor",
                "find me a doctor",
                "recommend a doctor",
                "looking for a doctor",
            ]
        ):
            tool = "DOCTOR_SEARCH"
            print("ðŸ¤– Local Intelligent Tool Selection:", tool)
            return tool

        # General
        if any(
            word in q
            for word in [
                "hello",
                "hi",
                "hey",
                "good morning",
                "good afternoon",
                "good evening",
            ]
        ):
            tool = "GENERAL"
            print("ðŸ¤– Local Intelligent Tool Selection:", tool)
            return tool

        # --------------------------------
        # Gemini Fallback
        # --------------------------------

        print("Using Gemini for intelligent tool selection...")

        template = """
        You are an AI Healthcare Coordinator.

        Select the BEST tool for the user's request.

        Available tools:

        DOCTOR_SEARCH:
        Use for finding or recommending doctors.

        APPOINTMENT_AVAILABILITY:
        Use for checking appointment slot availability.

        APPOINTMENT_BOOKING:
        Use for booking an appointment.

        PATIENT_HISTORY:
        Use for retrieving a patient's previous medical or appointment history.

        MEDICAL_RESEARCH:
        Use for medical research or healthcare-related information.

        EXTERNAL_API:
        Use this tool when information needs to be retrieved from an external REST API or external system.

        EMERGENCY:
        Use when the user's symptoms indicate a possible emergency.

        GENERAL:
        Use for greetings or general questions.

        Return ONLY one tool name.

        User Query:
        {query}
        """

        prompt = PromptTemplate(input_variables=["query"], template=template)

        try:

            response = llm.invoke(prompt.format(query=query))

            if isinstance(response.content, list):
                tool = response.content[0]["text"].strip()
            else:
                tool = str(response.content).strip()

            tool = tool.upper()

            valid_tools = [
                "DOCTOR_SEARCH",
                "APPOINTMENT_AVAILABILITY",
                "APPOINTMENT_BOOKING",
                "PATIENT_HISTORY",
                "MEDICAL_RESEARCH",
                "EXTERNAL_API",
                "EMERGENCY",
                "GENERAL",
            ]

            if tool not in valid_tools:
                print("Invalid tool selected:", tool)
                return "GENERAL"

            print("ðŸ¤– Gemini Intelligent Tool Selection:", tool)

            return tool

        except Exception as e:

            print("Tool Selection Error:", e)

            return "GENERAL"
    # ------------------------------------
    # Select Multiple Tools
    # ------------------------------------
    def select_multiple_tools(self, query):
        """
        Detect whether the user request requires
        one or multiple tools.
        """

        q = query.lower().strip()

        tools = []

        # --------------------------------
        # Emergency
        # --------------------------------
        if any(
            phrase in q
            for phrase in [
                "severe chest pain",
                "difficulty breathing",
                "can't breathe",
                "cannot breathe",
                "unconscious",
                "heavy bleeding",
                "stroke",
            ]
        ):
            tools.append("EMERGENCY")
            return tools

        # --------------------------------
        # Doctor Search
        # --------------------------------
        if any(
            phrase in q
            for phrase in [
                "need a doctor",
                "need a cardiologist",
                "need a dermatologist",
                "need a neurologist",
                "find a doctor",
                "find me a doctor",
                "find a cardiologist",
                "find a dermatologist",
                "find a neurologist",
                "recommend a doctor",
                "looking for a doctor",
                "need a specialist",
                "cardiologist",
                "dermatologist",
                "neurologist",
            ]
        ):
            tools.append("DOCTOR_SEARCH")

        # --------------------------------
        # Appointment Booking
        # --------------------------------
        if any(
            phrase in q
            for phrase in [
                "book appointment",
                "book an appointment",
                "book doctor",
                "book dr",
                "schedule appointment",
                "schedule a doctor",
                "make an appointment",
                "want to book",
            ]
        ):
            tools.append("APPOINTMENT_BOOKING")

        # --------------------------------
        # Appointment Availability
        # --------------------------------
        if any(
            phrase in q
            for phrase in [
                "available",
                "availability",
                "free slot",
                "free appointment",
            ]
        ) and any(
            phrase in q
            for phrase in [
                "doctor",
                "dr ",
                "slot",
                "appointment",
                "tomorrow",
                "today",
            ]
        ):
            tools.append("APPOINTMENT_AVAILABILITY")

        # --------------------------------
        # Patient History
        # --------------------------------
        if any(
            phrase in q
            for phrase in [
                "previous appointments",
                "past appointments",
                "appointment history",
                "my history",
                "previous visits",
                "past visits",
            ]
        ):
            tools.append("PATIENT_HISTORY")

        # --------------------------------
        # Medical Research
        # --------------------------------
        if any(
            phrase in q
            for phrase in [
                "what are the symptoms",
                "symptoms of",
                "causes of",
                "what causes",
                "medical information",
                "tell me about",
            ]
        ):
            tools.append("MEDICAL_RESEARCH")

        # --------------------------------
        # General
        # --------------------------------
        if not tools and any(
            word in q
            for word in [
                "hello",
                "hi",
                "hey",
                "good morning",
                "good afternoon",
                "good evening",
            ]
        ):
            tools.append("GENERAL")

        # --------------------------------
        # Fallback
        # --------------------------------
        if not tools:
            tools.append(self.select_tool(query))

        # Remove duplicates while preserving order
        tools = list(dict.fromkeys(tools))

        print("\nðŸ¤– MULTI-TOOL SELECTION:", tools)

        return tools
    # ------------------------------------
    # Execute Multiple Tools
    # ------------------------------------
    def execute_multiple_tools(self, query):
        """
        Execute all tools required for the user's request
        in the correct sequence.
        """

        print("\n========== MULTI-TOOL ORCHESTRATION ==========")
        print("User Query:", query)

        # --------------------------------
        # Check for pending booking / action
        # --------------------------------
        pending_booking = (
            self.conversation_state.get("pending_booking")
            or self.shared_memory.get("pending_booking")
        )
        pending_action = self.conversation_state.get("pending_action")

        if pending_booking and (
            pending_action in ["WAITING_FOR_TIME", "WAITING_FOR_ALTERNATIVE_SLOT"]
            or pending_booking.get("alternative_slots")
        ):

            print("\n========== PENDING BOOKING DETECTED IN MULTI-TOOL ==========")
            print("Pending Booking:", pending_booking)
            print("User Choice:", query)

            alternative_slots = pending_booking.get("alternative_slots", [])
            selected_slot = None

            for slot in alternative_slots:
                if slot["slot_time"].lower() in query.lower():
                    selected_slot = slot
                    break

            if not selected_slot and alternative_slots:
                if any(w in query.lower() for w in ["first", "1st", "1", "book that one", "yes"]):
                    selected_slot = alternative_slots[0]
                elif any(w in query.lower() for w in ["second", "2nd", "2"]) and len(alternative_slots) > 1:
                    selected_slot = alternative_slots[1]
                elif any(w in query.lower() for w in ["third", "3rd", "3"]) and len(alternative_slots) > 2:
                    selected_slot = alternative_slots[2]

            import re
            time_match = re.search(r'\b(\d{1,2}:\d{2}\s*(?:AM|PM))\b', query, re.IGNORECASE)
            if not time_match:
                time_match2 = re.search(r'\b(\d{1,2}\s*(?:AM|PM))\b', query, re.IGNORECASE)
                if time_match2:
                    parts = time_match2.group(1).upper().split()
                    slot_time_str = f"{parts[0]}:00 {parts[1]}"
                else:
                    slot_time_str = selected_slot["slot_time"] if selected_slot else None
            else:
                slot_time_str = time_match.group(1).upper()

            if slot_time_str:
                print("\nSelected Time for Booking:", slot_time_str)

                result = self.book_appointment(
                    patient_name=pending_booking["patient_name"],
                    phone=pending_booking["phone"],
                    doctor_id=int(pending_booking["doctor_id"]),
                    date=pending_booking["date"],
                    slot_time=slot_time_str,
                )

                if result.get("success"):
                    self.conversation_state.clear()
                    self.shared_memory.delete("pending_booking")

                return {
                    "success": result.get("success", False),
                    "query": query,
                    "workflow": ["APPOINTMENT_BOOKING"],
                    "results": [{**result, "tool": "APPOINTMENT_BOOKING"}],
                }

        # --------------------------------
        # Tool Selection
        # --------------------------------
        tools = self.select_multiple_tools(query)

        print("\nSelected Tools:")

        for index, tool in enumerate(tools, start=1):
            print(f"{index}. {tool}")

        results = []

        # --------------------------------
        # Execute tools sequentially
        # --------------------------------
        for tool in tools:

            print("\n------------------------------------------")
            print("Executing:", tool)
            print("------------------------------------------")

            result = self.execute_selected_tool(tool, query)

            results.append(result)

            # --------------------------------
            # Save doctor information
            # --------------------------------
            if tool == "DOCTOR_SEARCH" and result.get("success"):

                doctor = result.get("doctor")

                if doctor:

                    self.shared_memory.save("doctor_id", doctor["id"])

                    self.shared_memory.save("doctor", doctor["name"])

                    self.shared_memory.save("department", doctor["department"])

                    print("\nDoctor saved to shared memory.")

            # --------------------------------
            # Stop if emergency detected
            # --------------------------------
            if tool == "EMERGENCY":
                break

        print("\n========== MULTI-TOOL WORKFLOW ==========")

        for index, tool in enumerate(tools, start=1):
            print(f"{index}. {tool}")

        overall_success = all(
            result.get("success", False)
            for result in results
        )

        return {
            "success": overall_success,
            "query": query,
            "workflow": tools,
            "results": results
        }

    # ------------------------------------
    # Extract Appointment Details
    # ------------------------------------
    def extract_booking_details(self, query):

        import re
        from datetime import datetime, timedelta

        print("\n========== EXTRACTED BOOKING DETAILS ==========")

        # Default values
        patient_name = "UNKNOWN"
        phone = "UNKNOWN"
        doctor_id = "UNKNOWN"
        date = "UNKNOWN"
        slot_time = "UNKNOWN"

        q = query.strip()
        q_lower = q.lower()

        # -----------------------------------------
        # 1. PHONE NUMBER
        # -----------------------------------------
        phone_match = re.search(r'\b\d{10}\b', q)

        if phone_match:
            phone = phone_match.group()

        # -----------------------------------------
        # 2. DOCTOR ID FROM DOCTOR NAME OR DEPARTMENT
        # -----------------------------------------
        doctor_map = {k: str(v[0]) for k, v in DOCTOR_LOOKUP_MAP.items()}


        for doctor_name, doctor_value in doctor_map.items():

            if doctor_name in q_lower:
                doctor_id = doctor_value
                break

        if doctor_id == "UNKNOWN":
            saved_doctor_id = self.shared_memory.get("doctor_id")
            if saved_doctor_id:
                doctor_id = str(saved_doctor_id)

        # -----------------------------------------
        # 3. DATE
        # -----------------------------------------
        if "tomorrow" in q_lower:
            date = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
        elif "today" in q_lower:
            date = datetime.now().strftime("%Y-%m-%d")
        else:
            iso_match = re.search(r'\b(20\d{2}-\d{2}-\d{2})\b', q)
            if iso_match:
                date = iso_match.group(1)
            else:
                months = "(?:January|February|March|April|May|June|July|August|September|October|November|December|Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)"
                date_match1 = re.search(
                    rf'\b({months})\s+(\d{{1,2}})(?:st|nd|rd|th)?(?:\s*,?\s*(\d{{4}}))?\b',
                    q,
                    re.IGNORECASE,
                )
                date_match2 = re.search(
                    rf'\b(\d{{1,2}})(?:st|nd|rd|th)?\s+({months})(?:\s*,?\s*(\d{{4}}))?\b',
                    q,
                    re.IGNORECASE,
                )

                if date_match1:
                    month_name = date_match1.group(1)
                    day = int(date_match1.group(2))
                    year = int(date_match1.group(3)) if date_match1.group(3) else 2026
                    try:
                        parsed_date = datetime.strptime(
                            f"{month_name} {day} {year}",
                            "%B %d %Y" if len(month_name) > 3 else "%b %d %Y",
                        )
                        date = parsed_date.strftime("%Y-%m-%d")
                    except ValueError:
                        date = "UNKNOWN"
                elif date_match2:
                    day = int(date_match2.group(1))
                    month_name = date_match2.group(2)
                    year = int(date_match2.group(3)) if date_match2.group(3) else 2026
                    try:
                        parsed_date = datetime.strptime(
                            f"{month_name} {day} {year}",
                            "%B %d %Y" if len(month_name) > 3 else "%b %d %Y",
                        )
                        date = parsed_date.strftime("%Y-%m-%d")
                    except ValueError:
                        date = "UNKNOWN"

        # -----------------------------------------
        # 4. TIME
        # -----------------------------------------
        time_match = re.search(
            r'\b(\d{1,2}:\d{2}\s*(?:AM|PM))\b',
            q,
            re.IGNORECASE,
        )

        if time_match:
            slot_time = time_match.group(1).upper()
        else:
            time_match2 = re.search(
                r'\b(\d{1,2}\s*(?:AM|PM))\b',
                q,
                re.IGNORECASE,
            )
            if time_match2:
                parts = time_match2.group(1).upper().split()
                slot_time = f"{parts[0]}:00 {parts[1]}"

        # -----------------------------------------
        # 5. PATIENT NAME
        # -----------------------------------------
        months_set = {
            "january", "february", "march", "april", "may", "june",
            "july", "august", "september", "october", "november", "december",
            "jan", "feb", "mar", "apr", "jun", "jul", "aug", "sep", "oct", "nov", "dec",
            "tomorrow", "today"
        }

        # Check explicit "patient name: <Name>" or "patient <Name>"
        explicit_patient = re.search(
            r'(?:patient\s+name\s*(?:is|:)?|patient\s*(?:is|:))\s*([A-Za-z\s]+?)(?:,?\s*phone|,?\s*on|,?\s*for|,?\s*at|$)',
            q,
            re.IGNORECASE,
        )
        if explicit_patient:
            p_cand = explicit_patient.group(1).strip()
            if p_cand and p_cand.lower() not in ["an appointment", "appointment"]:
                patient_name = p_cand

        if patient_name == "UNKNOWN":
            for_matches = re.finditer(
                r'\bfor\s+([^,]+?)(?:,\s*phone|\s+phone|,\s*on|\s+on|,\s*at|\s+at|,\s*with|\s+with|$)',
                q,
                re.IGNORECASE,
            )
            for m in for_matches:
                cand = m.group(1).strip()
                cand_clean = re.sub(
                    r'^(?:an\s+|a\s+)?appointment(?:\s+for|\s+with)?\s*',
                    '',
                    cand,
                    flags=re.IGNORECASE,
                ).strip()
                cand_words = set(re.findall(r'\b[a-zA-Z]+\b', cand_clean.lower()))
                if (
                    cand_clean
                    and not (cand_words & months_set)
                    and not any(
                        t in cand_clean.lower()
                        for t in [
                            "am", "pm", "dr.", "dr ", "doctor",
                            "cardiologist", "dermatologist", "neurologist",
                        ]
                    )
                ):
                    patient_name = cand_clean
                    break

        if patient_name == "UNKNOWN":
            saved_name = self.shared_memory.get("patient_name")
            if saved_name:
                patient_name = saved_name

        # -----------------------------------------
        # FINAL DETAILS
        # -----------------------------------------

        details = {
            "patient_name": patient_name,
            "phone": phone,
            "doctor_id": doctor_id,
            "date": date,
            "slot_time": slot_time,
        }

        print(details)

        return details

    # ------------------------------------
    # Extract Appointment Availability Details
    # ------------------------------------
    def extract_availability_details(self, query):

        # Deterministic extraction first
        det = self.extract_booking_details(query)
        doc_id = det.get("doctor_id", "UNKNOWN")
        dt = det.get("date", "UNKNOWN")
        st = det.get("slot_time", "UNKNOWN")

        if doc_id != "UNKNOWN" and dt != "UNKNOWN" and st != "UNKNOWN":
            print("\n========== EXTRACTED AVAILABILITY DETAILS ==========")
            print(f"DOCTOR_ID: {doc_id}\nDATE: {dt}\nSLOT_TIME: {st}")
            return {
                "doctor_id": doc_id,
                "date": dt,
                "slot_time": st,
            }

        template = """
        You are an AI Healthcare Appointment Assistant.

        Extract appointment availability information from the user's query.

        Return ONLY in this exact format:

        DOCTOR_ID: <doctor_id or UNKNOWN>
        DATE: <date in YYYY-MM-DD or UNKNOWN>
        SLOT_TIME: <time or UNKNOWN>

        Known doctors:

        Dr. Ravi = doctor_id 1
        Dr. Priya = doctor_id 2
        Dr. Kumar = doctor_id 3

        Examples:

        User:
        Is Dr. Ravi available on August 18 at 11:30 AM?

        Answer:
        DOCTOR_ID: 1
        DATE: 2026-08-18
        SLOT_TIME: 11:30 AM

        User:
        Is Dr. Priya available on August 20 at 2:00 PM?

        Answer:
        DOCTOR_ID: 2
        DATE: 2026-08-20
        SLOT_TIME: 2:00 PM

        User Query:
        {query}
        """

        prompt = PromptTemplate(input_variables=["query"], template=template)

        try:

            response = llm.invoke(prompt.format(query=query))

            if isinstance(response.content, list):
                text = response.content[0]["text"].strip()
            else:
                text = str(response.content).strip()

            print("\n========== EXTRACTED AVAILABILITY DETAILS ==========")
            print(text)

            details = {}

            for line in text.splitlines():

                if ":" not in line:
                    continue

                key, value = line.split(":", 1)

                key = key.strip()
                value = value.strip()

                details[key] = value

            final_doc_id = details.get("DOCTOR_ID", "UNKNOWN")
            final_date = details.get("DATE", "UNKNOWN")
            final_slot = details.get("SLOT_TIME", "UNKNOWN")

            return {
                "doctor_id": final_doc_id if final_doc_id != "UNKNOWN" else doc_id,
                "date": final_date if final_date != "UNKNOWN" else dt,
                "slot_time": final_slot if final_slot != "UNKNOWN" else st,
            }

        except Exception as e:

            print("Availability Detail Extraction Error:", e)

            return {"doctor_id": doc_id, "date": dt, "slot_time": st}

    # ------------------------------------
    # Execute Selected Tool
    # ------------------------------------
    def execute_selected_tool(self, tool, query):
        """
        Execute the agent/tool selected by the LLM.
        """

        print("\n========== TOOL EXECUTION ==========")
        print("Selected Tool:", tool)
        print("User Query:", query)

        # --------------------------------
        # Doctor Search
        # --------------------------------
        if tool == "DOCTOR_SEARCH":
            department = self.understand_query(query)
            doctors = self.research_agent.get_doctors(department)
            if not doctors:
                return {
                    "success": False,
                    "tool": tool,
                    "message": f"No doctors available in {department}.",
                }

            doctor = self.doctor_agent.recommend_doctor(doctors)
            # Save selected doctor to shared memory
            self.shared_memory.save("doctor_id", doctor["id"])
            self.shared_memory.save("doctor_name", doctor["name"])
            self.shared_memory.save("department", doctor["department"])

            print("Doctor saved to shared memory.")

            return {
                "success": True,
                "tool": tool,
                "department": department,
                "doctor": dict(doctor),
                "message": f"Recommended doctor: {doctor['name']}",
            }

        # --------------------------------
        # Medical Research
        # --------------------------------
        elif tool == "MEDICAL_RESEARCH":
            department = self.understand_query(query)

            research = self.research_agent.research(query, department)

            return {"success": True, "tool": tool, "research": research}

        # --------------------------------
        # Patient History
        # --------------------------------
        elif tool == "PATIENT_HISTORY":
            patient_name = self.shared_memory.get("patient_name")
            if not patient_name:
                return {
                    "success": False,
                    "tool": tool,
                    "message": "Patient name is required to retrieve history.",
                }

            history = self.history_agent.get_patient_history(patient_name)

            return {
                "success": True,
                "tool": tool,
                "patient_name": patient_name,
                "history": history,
            }

        # --------------------------------
        # Emergency
        # --------------------------------
        elif tool == "EMERGENCY":
            return {
                "success": True,
                "tool": tool,
                "response": (
                    "ðŸš¨ EMERGENCY DETECTED\n\n"
                    "Your symptoms may require immediate medical attention.\n\n"
                    "Please visit the nearest Emergency Department "
                    "or call emergency services immediately."
                ),
            }

        # --------------------------------
        # Appointment Availability
        # --------------------------------
        elif tool == "APPOINTMENT_AVAILABILITY":

            print("\n========== APPOINTMENT AVAILABILITY ==========")

            # Extract details directly from user query
            details = self.extract_availability_details(query)

            print("\nExtracted Details:")
            print(details)

            # --------------------------------
            # Check required fields
            # --------------------------------

            required_fields = [
                "doctor_id",
                "date",
                "slot_time"
            ]

            missing_fields = []

            for field in required_fields:

                if details[field] == "UNKNOWN":
                    missing_fields.append(field)

            if missing_fields:

                missing_result = self.handle_missing_booking_details(details)

                return {
                    **missing_result,
                    "tool": tool
                }

            # --------------------------------
            # Convert doctor ID
            # --------------------------------

            try:

                doctor_id = int(details["doctor_id"])

            except ValueError:

                return {
                    "success": False,
                    "tool": tool,
                    "message": "Invalid doctor ID.",
                    "details": details
                }

            # --------------------------------
            # Check availability using Agent
            # --------------------------------

            result = self.appointment_agent.check_availability(
                doctor_id=doctor_id,
                slot_time=details["slot_time"],
                appointment_date=details["date"]
            )

            # --------------------------------
            # Return result
            # --------------------------------

            return {
                **result,
                "tool": tool
            }

        # --------------------------------
        # Appointment Booking
        # --------------------------------

        elif tool == "APPOINTMENT_BOOKING":

            print("\n========== APPOINTMENT BOOKING ==========")

            details = self.extract_booking_details(query)

            print("\nExtracted Details:")
            print(details)

            # --------------------------------
            # Use doctor selected by previous tool
            # --------------------------------

            if details["doctor_id"] == "UNKNOWN":

                saved_doctor_id = self.shared_memory.get(
                    "doctor_id"
                )

                if saved_doctor_id:

                    details["doctor_id"] = str(
                        saved_doctor_id
                    )

                    print(
                        "Using doctor from shared memory:",
                        saved_doctor_id
                    )

            # --------------------------------
            # Check required details
            # --------------------------------

            required_fields = [
                "patient_name",
                "phone",
                "doctor_id",
                "date",
                "slot_time"
            ]

            missing_fields = []

            for field in required_fields:

                if details[field] == "UNKNOWN":
                    missing_fields.append(field)

            print(
                "Missing Fields:",
                missing_fields
            )

            # --------------------------------
            # WAITING FOR TIME
            # --------------------------------

            if (
                details["slot_time"] == "UNKNOWN"
                and not any(
                    field in missing_fields
                    for field in [
                        "patient_name",
                        "phone",
                        "doctor_id",
                        "date"
                    ]
                )
            ):

                print(
                    "\n========== WAITING FOR TIME =========="
                )

                # Save conversation state
                self.conversation_state[
                    "pending_action"
                ] = "WAITING_FOR_TIME"

                # Save all known booking details
                self.conversation_state[
                    "pending_booking"
                ] = {
                    "patient_name": details[
                        "patient_name"
                    ],
                    "phone": details[
                        "phone"
                    ],
                    "doctor_id": int(
                        details["doctor_id"]
                    ),
                    "date": details["date"]
                }

                print(
                    "Conversation State:",
                    self.conversation_state
                )

                return {
                    "success": False,
                    "tool": tool,
                    "pending": True,
                    "requires_user_input": True,
                    "pending_action": "WAITING_FOR_TIME",
                    "message": (
                        "What time would you like "
                        "to book the appointment?"
                    ),
                    "details": details
                }

            # --------------------------------
            # Other Missing Details
            # --------------------------------

            if missing_fields:

                return {
                    "success": False,
                    "tool": tool,
                    "message": (
                        "Missing appointment information: "
                        + ", ".join(missing_fields)
                    ),
                    "details": details
                }

            # --------------------------------
            # Convert doctor ID
            # --------------------------------

            try:

                doctor_id = int(
                    details["doctor_id"]
                )

            except ValueError:

                return {
                    "success": False,
                    "tool": tool,
                    "message": "Invalid doctor ID.",
                    "details": details
                }

            # --------------------------------
            # Book Appointment
            # --------------------------------

            result = self.book_appointment(
                patient_name=details["patient_name"],
                phone=details["phone"],
                doctor_id=doctor_id,
                date=details["date"],
                slot_time=details["slot_time"]
            )

            # --------------------------------
            # Handle unavailable slot
            # --------------------------------

            if not result.get("success"):

                alternative_slots = result.get(
                    "alternative_slots",
                    []
                )

                if alternative_slots:

                    pending_booking = {
                        "patient_name": details[
                            "patient_name"
                        ],
                        "phone": details[
                            "phone"
                        ],
                        "doctor_id": doctor_id,
                        "date": details["date"],
                        "alternative_slots": alternative_slots
                    }

                    self.shared_memory.save(
                        "pending_booking",
                        pending_booking
                    )
                    self.conversation_state["pending_action"] = "WAITING_FOR_ALTERNATIVE_SLOT"
                    self.conversation_state["pending_booking"] = pending_booking

                    print(
                        "\n========== PENDING BOOKING SAVED =========="
                    )

                    print(
                        pending_booking
                    )

                    return {
                        **result,
                        "tool": tool,
                        "requires_user_choice": True,
                        "pending_booking": pending_booking
                    }

                return {
                    **result,
                    "tool": tool
                }

            # --------------------------------
            # Successful booking
            # --------------------------------
            self.conversation_state.clear()
            self.shared_memory.delete("pending_booking")

            return {
                **result,
                "tool": tool
            }
        # --------------------------------
        # External REST API
        # --------------------------------
        elif tool == "EXTERNAL_API":

            print("\n========== EXTERNAL API ==========")

            # Log API request start
            self.logging_agent.log(
                "External API",
                "API Request Started"
            )

            try:

                result = get_external_information()

                print("External API Result:")
                print(result)

                # Log success or failure based on API result
                if result.get("success", False):

                    self.logging_agent.log(
                        "External API",
                        "API Request Completed",
                        "Success"
                    )

                else:

                    self.logging_agent.log(
                        "External API",
                        "API Request Failed",
                        "Failed"
                    )

                return {
                    "success": result.get("success", False),
                    "tool": tool,
                    "result": result,
                }

            except Exception as e:

                print("External API Error:", e)

                self.logging_agent.log(
                    "External API",
                    f"API Error: {str(e)}",
                    "Failed"
                )

                return {
                    "success": False,
                    "tool": tool,
                    "result": {
                        "success": False,
                        "message": str(e)
                    }
                }

        # --------------------------------
        # General
        # --------------------------------
        elif tool == "GENERAL":
            return {
                "success": True,
                "tool": tool,
                "message": (
                    "Hello! I am your AI Healthcare Assistant. " "How can I help you?"
                ),
            }

        # --------------------------------
        # Unknown Tool
        # --------------------------------
        else:
            return {"success": False, "tool": tool, "message": "Unknown tool selected."}
    # ------------------------------------
    # Handle Missing Appointment Details
    # ------------------------------------
    def handle_missing_booking_details(self, details):

        missing_fields = []

        for field in ["patient_name", "phone", "date", "slot_time"]:
            if details.get(field) == "UNKNOWN":
                missing_fields.append(field)

        if not missing_fields:
            return None

        print("\n========== MISSING BOOKING DETAILS ==========")

        print("Missing:", missing_fields)

        message = (
            "I found the doctor for your appointment.\n\n"
            "Please provide the following details:\n"
        )

        field_names = {
            "patient_name": "Patient name",
            "phone": "Phone number",
            "date": "Appointment date",
            "slot_time": "Preferred time",
        }

        for field in missing_fields:
            message += f"- {field_names[field]}\n"

        return {
            "success": False,
            "status": "MISSING_INFORMATION",
            "missing_fields": missing_fields,
            "message": message,
            "details": details,
        }
    # ------------------------------------
    # Dynamic Orchestration
    # ------------------------------------
    def dynamic_orchestrate(self, query):
        """
        Dynamically decide which tools/agents are required
        for the user's request and execute them in sequence.
        """

        print("\n==========================================")
        print("DYNAMIC ORCHESTRATOR")
        print("==========================================")

        print("User Query:", query)

        # --------------------------------
        # STEP 1: Select primary tool
        # --------------------------------

        primary_tool = self.select_tool(query)

        print("\nPrimary Tool:", primary_tool)

        # --------------------------------
        # STEP 2: Emergency handling
        # --------------------------------

        if primary_tool == "EMERGENCY":

            result = self.execute_selected_tool(primary_tool, query)

            return {
                "success": True,
                "query": query,
                "workflow": [primary_tool],
                "results": [result],
            }

        # --------------------------------
        # STEP 3: Execute primary tool
        # --------------------------------

        primary_result = self.execute_selected_tool(primary_tool, query)

        workflow = [primary_tool]
        results = [primary_result]

        # --------------------------------
        # STEP 4: Dynamic follow-up
        # --------------------------------

        if primary_tool == "DOCTOR_SEARCH":

            doctor_result = primary_result

            if doctor_result.get("success"):

                doctor = doctor_result.get("doctor")

                if doctor:

                    self.shared_memory.save("doctor_id", doctor["id"])

                    self.shared_memory.save("doctor", doctor["name"])

                    self.shared_memory.save("department", doctor["department"])

                    print("\nDoctor saved to shared memory.")

            # No automatic second tool yet.
            # The orchestrator has completed the
            # required workflow for this query.

        elif primary_tool == "APPOINTMENT_AVAILABILITY":

            # Availability is already a complete workflow.
            print("\nAvailability workflow completed.")

        elif primary_tool == "APPOINTMENT_BOOKING":

            # Booking already includes:
            # availability â†’ booking â†’ notification
            print("\nBooking workflow completed.")

        elif primary_tool == "MEDICAL_RESEARCH":

            print("\nMedical research workflow completed.")

        elif primary_tool == "PATIENT_HISTORY":

            print("\nPatient history workflow completed.")

        elif primary_tool == "GENERAL":

            print("\nGeneral conversation workflow completed.")

        # --------------------------------
        # STEP 5: Final orchestration result
        # --------------------------------

        print("\n========== DYNAMIC WORKFLOW ==========")

        for index, step in enumerate(workflow, start=1):
            print(f"{index}. {step}")

        return {"success": True, "query": query, "workflow": workflow, "results": results}

    # ------------------------------------
    # Understand User Query
    # ------------------------------------
    def understand_query(self, query):
        q = query.lower().strip()

        # Direct Doctor Name Matches
        for doc_key, doc_info in DOCTOR_LOOKUP_MAP.items():
            if doc_key in q:
                print(f"Doctor Name Direct Match: {doc_info[1]} -> {doc_info[2]}")
                return doc_info[2]

        # 1. Cardiology
        if any(
            word in q
            for word in [
                "cardiology",
                "cardiologist",
                "cardio",
                "chest pain",
                "chest pressure",
                "chest tightness",
                "chest lo manta",
                "gundello manta",
                "gunde noppi",
                "gunde",
                "heart",
                "cardiac",
                "angina",
                "blood pressure",
                "bp",
                "palpitation",
                "palpitations",
                "fast heart",
                "irregular heartbeat",
            ]
        ):
            print("Local Detection: Cardiology")
            return "Cardiology"

        # 2. Dermatology
        elif any(
            word in q
            for word in [
                "dermatology",
                "dermatologist",
                "skin",
                "rash",
                "acne",
                "pimple",
                "pimples",
                "itching",
                "duradha",
                "charma",
                "hair fall",
                "allergy",
                "eczema",
                "psoriasis",
                "gajjikada",
                "mabbulu",
                "mukhapaimacchi",
                "daddurlu",
                "spots",
                "boils",
                "urticaria",
            ]
        ):
            print("Local Detection: Dermatology")
            return "Dermatology"

        # 3. Neurology
        elif any(
            word in q
            for word in [
                "neurology",
                "neurologist",
                "headache",
                "migraine",
                "dizziness",
                "vertigo",
                "thalanoppi",
                "thala noppi",
                "thala thiragadam",
                "thiragadam",
                "thimmarulu",
                "nerve",
                "nerves",
                "tingling",
                "numbness",
                "fainting",
                "seizure",
                "memory loss",
                "head pain",
            ]
        ):
            print("Local Detection: Neurology")
            return "Neurology"

        # 4. Orthopedics
        elif any(
            word in q
            for word in [
                "orthopedics",
                "orthopedic",
                "orthopedist",
                "ortho",
                "knee",
                "knee pain",
                "back pain",
                "spine",
                "bone",
                "bones",
                "joint",
                "joints",
                "arthritis",
                "fracture",
                "shoulder pain",
                "neck pain",
                "hip pain",
                "nadumu noppi",
                "keella noppulu",
                "keellu",
                "mokaalu",
                "mokaalla noppi",
                "kaalla noppulu",
                "kaalu noppi",
                "cheyyi noppi",
                "spondylitis",
                "slip disc",
            ]
        ):
            print("Local Detection: Orthopedics")
            return "Orthopedics"

        # 5. Pediatrics
        elif any(
            word in q
            for word in [
                "pediatrics",
                "pediatric",
                "pediatrician",
                "child",
                "children",
                "baby",
                "infant",
                "toddler",
                "kid",
                "kids",
                "newborn",
                "child fever",
                "baby cold",
                "baby cough",
                "vaccination",
                "immunization",
                "pillalu",
                "pilla",
                "babu",
                "papa",
                "pillala jwaram",
                "pillala arogyam",
            ]
        ):
            print("Local Detection: Pediatrics")
            return "Pediatrics"

        # 6. General Medicine
        elif any(
            word in q
            for word in [
                "general medicine",
                "general physician",
                "physician",
                "fever",
                "high temperature",
                "cold",
                "body ache",
                "body pain",
                "fatigue",
                "weakness",
                "viral",
                "infection",
                "shivering",
                "chills",
                "diabetes",
                "thyroid",
                "jwaram",
                "chalijwaram",
                "neerasam",
                "ontilo noppulu",
                "general checkup",
                "routine checkup",
                "doctor checkup",
            ]
        ):
            print("Local Detection: General Medicine")
            return "General Medicine"

        # 7. Gynecology
        elif any(
            word in q
            for word in [
                "gynecology",
                "gynecologist",
                "period",
                "periods",
                "menstrual",
                "menstruation",
                "pregnancy",
                "pregnant",
                "pcod",
                "pcos",
                "ovary",
                "uterus",
                "pelvic",
                "vaginal",
                "garbhini",
                "mahila",
                "periods problem",
                "nellasari",
                "kattukovaali",
                "missed period",
            ]
        ):
            print("Local Detection: Gynecology")
            return "Gynecology"

        # 8. Gastroenterology
        elif any(
            word in q
            for word in [
                "gastroenterology",
                "gastroenterologist",
                "gastro",
                "stomach",
                "abdomen",
                "abdominal",
                "acidity",
                "gas",
                "gerd",
                "indigestion",
                "ulcer",
                "vomiting",
                "nausea",
                "diarrhea",
                "loose motion",
                "motions",
                "constipation",
                "liver",
                "bloating",
                "kadupu",
                "kadupu noppi",
                "kadupulo manta",
                "ajeernam",
                "vankulu",
            ]
        ):
            print("Local Detection: Gastroenterology")
            return "Gastroenterology"

        # 9. Pulmonology
        elif any(
            word in q
            for word in [
                "pulmonology",
                "pulmonologist",
                "asthma",
                "cough",
                "chronic cough",
                "wheezing",
                "lungs",
                "lung",
                "bronchitis",
                "pneumonia",
                "phlegm",
                "mucus",
                "dry cough",
                "wet cough",
                "daggulu",
                "daggu",
                "aayasam",
                "swasa ibbandhi",
                "respiratory",
            ]
        ):
            print("Local Detection: Pulmonology")
            return "Pulmonology"

        # 10. ENT & Ophthalmology
        elif any(
            word in q
            for word in [
                "ent",
                "ophthalmology",
                "ophthalmologist",
                "ent specialist",
                "ear",
                "ear pain",
                "nose",
                "throat",
                "sore throat",
                "tonsil",
                "tonsillitis",
                "sinus",
                "sinusitis",
                "eye",
                "eyes",
                "vision",
                "hearing",
                "red eye",
                "watery eye",
                "chevilo noppi",
                "chevi",
                "gontu noppi",
                "gontu",
                "kallu",
                "kalla manta",
            ]
        ):
            print("Local Detection: ENT & Ophthalmology")
            return "ENT & Ophthalmology"

        # If query is a general doctor query, return "General" so caller presents all options
        if any(phrase in q for phrase in [
            "what doctors", "which doctors", "available doctors", "show all doctors", "list all doctors",
            "i need a doctor", "i want a doctor", "find a doctor", "need doctor", "doctor",
            "doctor kavali", "doctors evaru unnaru"
        ]) and not any(spec in q for spec in ["cardio", "derma", "neuro", "ortho", "pediatric", "physician", "gyneco", "gastro", "pulmono", "ent", "dr."]):
            return "General"

        # Check shared memory only for explicit follow-up booking confirmations
        if any(w in q for w in ["yes", "ok", "confirm", "book it", "schedule"]):
            saved_dept = self.shared_memory.get("department")
            if saved_dept in VALID_DEPARTMENTS:
                print(f"Context Detection: Retaining previous department {saved_dept}")
                return saved_dept

        # ---------- Gemini Fallback ----------
        print("Using Gemini for department detection...")
        dept_options_str = "\n".join(VALID_DEPARTMENTS)
        template = f"""
You are an AI Healthcare Assistant.
Classify the patient's medical symptoms or request into EXACTLY ONE of these hospital departments:
{dept_options_str}

Reply ONLY with the exact department name from the list above.

User Query:
{{query}}
"""
        prompt = PromptTemplate(input_variables=["query"], template=template)
        try:
            response = llm.invoke(prompt.format(query=query))
            if isinstance(response.content, list):
                department = response.content[0].get("text", "").strip() if isinstance(response.content[0], dict) else str(response.content[0]).strip()
            else:
                department = str(response.content).strip()

            for valid in VALID_DEPARTMENTS:
                if valid.lower() in department.lower():
                    return valid

            return "Unknown"
        except Exception as e:
            print("Gemini Department Error:", e)
            return "Unknown"

