import os
import sys

# Ensure UTF-8 output on Windows
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

from agents.coordinator_agent import CoordinatorAgent
from agents.doctor_agent import DoctorAgent
from agents.history_agent import HistoryAgent
from agents.planning_agent import PlanningAgent
from agents.decision_agent import DecisionAgent
from agents.research_agent import ResearchAgent
from tools.doctor_tools import get_all_doctors
from tools.history_tools import get_patient_history_by_name, get_patient_history


def run_e2e_tests():
    print("=" * 60)
    print("🚀 RUNNING END-TO-END HEALTHCARE SYSTEM TEST SUITE")
    print("=" * 60)

    # ---------------------------------------------------------
    # TEST 1: Doctor Tools & Doctor Agent
    # ---------------------------------------------------------
    print("\n[TEST 1] Testing Doctor Tools and Doctor Agent...")
    all_docs = get_all_doctors()
    assert len(all_docs) >= 3, f"Expected at least 3 doctors, got {len(all_docs)}"
    print(f"✔ get_all_doctors() returned {len(all_docs)} doctors.")

    doc_agent = DoctorAgent()
    cardio_docs = doc_agent.find_doctor_by_department("Cardiology")
    cardio_doc = cardio_docs[0] if isinstance(cardio_docs, list) else cardio_docs
    assert cardio_doc is not None and cardio_doc["name"] == "Dr. Ravi"
    print(f"✔ find_doctor_by_department('Cardiology') returned {cardio_doc['name']}.")

    # ---------------------------------------------------------
    # TEST 2: Planning Agent Fallback
    # ---------------------------------------------------------
    print("\n[TEST 2] Testing Planning Agent Fallback...")
    plan_agent = PlanningAgent()
    fallback_plan = plan_agent.create_fallback_plan("I have severe chest pain")
    assert "Decision Agent" in fallback_plan["workflow"]
    print("✔ Planning Agent generated correct fallback plan for emergency symptoms.")

    fallback_book = plan_agent.create_fallback_plan("I want to book an appointment with Dr. Priya tomorrow")
    assert "Appointment Booking" in fallback_book["workflow"]
    print("✔ Planning Agent generated correct fallback plan for booking.")

    # ---------------------------------------------------------
    # TEST 3: History Agent (Name & Phone)
    # ---------------------------------------------------------
    print("\n[TEST 3] Testing History Agent (Name & Phone)...")
    hist_agent = HistoryAgent()
    history_by_name = hist_agent.get_patient_history(patient_name="John Doe")
    assert isinstance(history_by_name, list)
    print("✔ History Agent lookup by name passed.")

    history_by_phone = hist_agent.get_patient_history(phone="9999999999")
    assert isinstance(history_by_phone, list)
    print("✔ History Agent lookup by phone passed.")

    # ---------------------------------------------------------
    # TEST 4: Coordinator Multi-Turn Conversational Booking
    # ---------------------------------------------------------
    print("\n[TEST 4] Testing Multi-Turn Conversational Booking Flow...")
    coord = CoordinatorAgent()
    coord.conversation_state.clear()

    # Step 1: Initial query with symptom
    r1 = coord.process_query("I have chest pain and need a cardiologist")
    assert "Dr. Ravi" in r1["response"] or "Cardiology" in r1["response"]
    print("✔ Turn 1 passed: Doctor recommended.")

    # Step 2: User wants to book
    r2 = coord.process_query("I want to book an appointment tomorrow")
    assert coord.conversation_state.get("pending_action") == "WAITING_FOR_PATIENT_NAME"
    print("✔ Turn 2 passed: Prompted for patient name.")

    # Step 3: Provide name
    r3 = coord.process_query("Sarah Connor")
    assert coord.conversation_state.get("pending_action") == "WAITING_FOR_PHONE"
    print("✔ Turn 3 passed: Prompted for phone number.")

    # Step 4: Provide phone
    r4 = coord.process_query("9876501234")
    assert coord.conversation_state.get("pending_action") == "WAITING_FOR_TIME"
    print("✔ Turn 4 passed: Prompted for appointment time.")

    # Step 5: Provide time
    r5 = coord.process_query("10:00 AM")
    assert "successfully booked" in r5["response"] or "unavailable" in r5["response"]
    print(f"✔ Turn 5 passed: Final outcome: {r5['response'][:60]}...")

    # ---------------------------------------------------------
    # TEST 5: Coordinator Single-Shot Direct Booking
    # ---------------------------------------------------------
    print("\n[TEST 5] Testing Single-Shot Direct Booking...")
    coord2 = CoordinatorAgent()
    coord2.conversation_state.clear()
    r_direct = coord2.process_query(
        "Book an appointment with Dr. Priya for August 25 at 2:00 PM for Mark Davis, phone 9123456780"
    )
    assert "successfully booked" in r_direct["response"] or "unavailable" in r_direct["response"]
    print(f"✔ Single-Shot Booking passed: {r_direct['response'][:60]}...")

    # ---------------------------------------------------------
    # TEST 6: Booking Cancellation Flow
    # ---------------------------------------------------------
    print("\n[TEST 6] Testing Booking Cancellation...")
    coord3 = CoordinatorAgent()
    coord3.conversation_state.clear()
    coord3.process_query("I want to book an appointment with Dr. Kumar tomorrow")
    assert coord3.conversation_state.get("pending_action") is not None
    r_cancel = coord3.process_query("cancel")
    assert coord3.conversation_state.get("pending_action") is None
    assert "cancelled" in r_cancel["response"].lower()
    print("✔ Cancellation flow passed.")

    # ---------------------------------------------------------
    # TEST 7: Multi-Tool Orchestration & Emergency
    # ---------------------------------------------------------
    print("\n[TEST 7] Testing Multi-Tool Orchestration & Emergency...")
    coord4 = CoordinatorAgent()
    r_emerg = coord4.execute_multiple_tools("I cannot breathe and have severe chest pain")
    assert any(res.get("tool") == "EMERGENCY" for res in r_emerg["results"])
    print("✔ Emergency workflow orchestration passed.")

    # ---------------------------------------------------------
    # TEST 8: Availability Extraction Accuracy
    # ---------------------------------------------------------
    print("\n[TEST 8] Testing Availability Extraction...")
    coord5 = CoordinatorAgent()
    avail = coord5.extract_availability_details("Is Dr. Ravi available on August 18 at 11:30 AM?")
    assert avail["doctor_id"] == "1"
    assert "08-18" in avail["date"]
    assert "11:30" in avail["slot_time"]
    print(f"✔ Availability Extraction accurate: {avail}")

    print("\n" + "=" * 60)
    print("🎉 ALL END-TO-END SCENARIO TESTS PASSED SUCCESSFULLY!")
    print("=" * 60)


if __name__ == "__main__":
    run_e2e_tests()
