from agents.doctor_agent import DoctorAgent
from agents.appointment_agent import AppointmentAgent
from agents.notification_agent import NotificationAgent
from agents.decision_agent import DecisionAgent
from agents.planning_agent import PlanningAgent
from agents.research_agent import ResearchAgent
from agents.history_agent import HistoryAgent
from agents.logging_agent import LoggingAgent
from config import llm
from langchain_core.prompts import PromptTemplate

from memory.shared_memory import SharedMemory
from memory.short_memory import ShortTermMemory
from memory.long_memory import LongTermMemory

import time


class CoordinatorAgent:

    def __init__(self):
        self.doctor_agent = DoctorAgent()
        self.appointment_agent = AppointmentAgent()
        self.notification_agent = NotificationAgent()
        self.decision_agent = DecisionAgent()
        self.planning_agent = PlanningAgent()
        self.research_agent = ResearchAgent()
        self.history_agent = HistoryAgent()
        self.logging_agent = LoggingAgent()

        # Memory Systems
        self.shared_memory = SharedMemory()
        self.short_memory = ShortTermMemory()
        self.long_memory = LongTermMemory()

    # ------------------------------------
    # Process AI Query
    # ------------------------------------
    def process_query(self, query):
        activities = []
        total_start = time.time()
        print("STEP 1: Starting Planning Agent")
        plan = self.planning_agent.create_plan(query)
        self.logging_agent.log(
            "Planning Agent",
            "Workflow Created"
        )
        activities.append("✔ Planning Agent Completed")
        print("STEP 1 Finished")
        print("\n========== AI WORKFLOW PLAN ==========")
        print(plan)
        print("STEP 2: Starting Decision Agent")
        decision = self.decision_agent.analyze(query)
        self.logging_agent.log(
            "Decision Agent",
            f"Decision: {decision}"
        )
        activities.append("✔ Decision Agent Completed")
        print("STEP 2 Finished")
        print("Decision:", decision)

        if decision == "Emergency":
            self.logging_agent.log(
                "Decision Agent",
                "Emergency Detected"
            )
            activities = [
                "✔ Planning Agent Completed",
                "✔ Decision Agent Completed",
                "🚨 Emergency Detected",
                "✔ Workflow Completed"
            ]

            return {
                "response": (
                    "🚨 EMERGENCY DETECTED\n\n"
                    "Your symptoms may require immediate medical attention.\n\n"
                    "Please visit the nearest Emergency Department or call emergency services immediately."
                ),
                "history": [],
                "research": "",
                "activities": activities
            }

        print("🔥 PROCESS_QUERY FUNCTION CALLED 🔥")

        print("\n===== Coordinator Agent Started =====")
        print("User Query:", query)

        print("STEP 3: Starting Department Detection")
        department = self.understand_query(query)
        self.logging_agent.log(
            "Department Detection",
            department
        )
        activities.append("✔ Department Detection Completed")
        print("STEP 3 Finished")

        research = self.research_agent.research(
            query,
            department
        )
        self.logging_agent.log(
            "Research Agent",
            "Medical Research Completed"
        )
        activities.append("✔ Research Agent Completed")

        print("\n========== RESEARCH AGENT ==========")
        print(research)

        print("Detected Department:", department)

        # Save user query
        self.shared_memory.save("query", query)
        self.shared_memory.save("department", department)
        self.short_memory.add("User", query)

        valid_departments = [
            "Cardiology",
            "Dermatology",
            "Neurology"
        ]

        if department not in valid_departments:
            print("Department not recognized:", department)
            self.short_memory.add(
                "Assistant",
                "Unable to identify department."
            )

            return {
                "response": (
                    "Sorry, I couldn't determine the correct department. "
                    "Please describe your symptoms in more detail."
                ),
                "history": []
            }

        print("Searching doctors for:", department)

        doctors = self.research_agent.get_doctors(department)

        print(f"Doctors Found: {len(doctors)}")

        for doctor in doctors:
            print("Doctor Details:", dict(doctor))

        if not doctors:
            print("No doctors available")
            self.short_memory.add(
                "Assistant",
                "No doctors available."
            )

            return {
                "response": f"Sorry, no doctors are available in {department}.",
                "history": []
            }

        doctor = self.doctor_agent.recommend_doctor(doctors)
        self.logging_agent.log(
            "Doctor Agent",
            f"Recommended {doctor['name']}"
        )
        activities.append("✔ Doctor Recommendation Completed")

        print("\n========== DOCTOR AGENT ==========")
        print("Recommended:", doctor["name"])

        print("Selected Doctor:", doctor["name"])
        # ---------- HISTORY AGENT ----------
        patient_name = self.shared_memory.get("patient_name")
        history = []
        print("\n========== HISTORY AGENT ==========")
        if patient_name:
            history = self.history_agent.get_patient_history(patient_name)

            if history:
                print("Previous Appointments:")

                for record in history:
                    print(
                        f"{record['appointment_date']} | "
                        f"{record['doctor_name']} | "
                        f"{record['department']}"
                    )

            else:
                print("No previous appointments found.")
        else:
            print("No patient selected yet.")
        self.logging_agent.log(
            "History Agent",
            "Patient History Checked"
        )
        # Save recommendation
        activities.append("✔ History Retrieved")
        self.shared_memory.save("doctor", doctor["name"])
        self.shared_memory.save("department", doctor["department"])
        self.shared_memory.save("available_time", doctor["available_time"])
        self.short_memory.add(
            "Assistant",
            f"Recommended {doctor['name']}"
        )

        print("\n========== SHARED MEMORY ==========")
        print(self.shared_memory.get_all())

        print("\n========== SHORT TERM MEMORY ==========")
        print(self.short_memory.history())

        print("\n===== Coordinator Agent Finished =====\n")
        activities.append("✔ Workflow Completed")
        response = (
        
            f"Based on your symptoms, I recommend consulting "
            f"{doctor['name']} from the "
            f"{doctor['department']} department.\n\n"
            f"🕒 Available Time: {doctor['available_time']}\n\n"
            f"Please book an appointment from the Home page."
        )
        print(f"\nTOTAL EXECUTION TIME: {time.time() - total_start:.2f} seconds")
        # Log completion of the entire workflow
        self.logging_agent.log(
            "Coordinator",
            "Workflow Completed"
        )

        return {
            "response": response,
            "history": history,
            "research": research,
            "activities": activities
        }
    # ------------------------------------
    # Find Doctor
    # ------------------------------------
    def find_doctor(self, department):
        return self.research_agent.get_doctors(department)

    # ------------------------------------
    # Book Appointment
    # ------------------------------------
    def book_appointment(self, patient_name, phone, doctor_id, slot_id,date):

        result = self.appointment_agent.book_appointment(
            patient_name,
            phone,
            doctor_id,
            slot_id,
            date
        )

        # Save booking details
        self.shared_memory.save("patient_name", patient_name)
        self.shared_memory.save("appointment_date", date)
        self.shared_memory.save("doctor_id", doctor_id)

        self.short_memory.add(
            "Assistant",
            f"Appointment booked for {patient_name}"
        )

        print("\n========== UPDATED SHARED MEMORY ==========")
        print(self.shared_memory.get_all())

        return result

    # ------------------------------------
    # Send Email Confirmation
    # ------------------------------------
    def send_confirmation(
            self,
            patient_name,
            doctor_name,
            date,
            time):

        self.short_memory.add(
            "Assistant",
            "Confirmation email sent."
        )

        return self.notification_agent.send_confirmation(
            patient_name,
            doctor_name,
            date,
            time
        )

    # ------------------------------------
    # Get Patient History
    # ------------------------------------
    def get_patient_history(self, patient_name):

        history = self.long_memory.get_patient_history(patient_name)

        return history

    # ------------------------------------
    # Understand User Query using Gemini
    # ------------------------------------
    def understand_query(self, query):
        # ---------- Fast Local Detection ----------
        q = query.lower()
        # Cardiology
        if any(word in q for word in [
            "chest",
            "heart",
            "bp",
            "blood pressure",
            "palpitation"
        ]):
            print("Local Detection: Cardiology")
            return "Cardiology"

        # Dermatology
        elif any(word in q for word in [
            "skin",
            "rash",
            "acne",
            "pimple",
            "pimples",
            "itching",
            "hair fall",
            "allergy"
        ]):
            print("Local Detection: Dermatology")
            return "Dermatology"

        # Neurology
        elif any(word in q for word in [
            "headache",
            "migraine",
            "dizziness",
            "memory",
            "seizure",
            "weakness",
            "numbness",
            "left hand",
            "right hand",
            "hand pain",
            "leg pain",
            "arm pain",
            "nerve",
            "tingling"
        ]):
            print("Local Detection: Neurology")
            return "Neurology"

        # ---------- Gemini Fallback ----------
        print("Using Gemini for department detection...")

        template = """
You are an AI Healthcare Assistant.

Reply ONLY with one of these:
Cardiology
Dermatology
Neurology

User Query:
{query}
"""

        prompt = PromptTemplate(
            input_variables=["query"],
            template=template
        )

        try:
            response = llm.invoke(prompt.format(query=query))

            if isinstance(response.content, list):
                department = response.content[0]["text"].strip()
            else:
                department = str(response.content).strip()

            print("Gemini Response:", department)

            return department

        except Exception as e:
            print("Gemini Error:", e)
            return "Unknown"