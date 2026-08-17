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

def test_all_user_requirements():
    print("=" * 70)
    print("🏥 HEALTHCARE AI ASSISTANT - COMPREHENSIVE REQUIREMENT TESTS")
    print("=" * 70)

    coord = CoordinatorAgent()

    # -------------------------------------------------------------
    # SCENARIO 1: English Symptom Query (Headache & Dizziness)
    # Expected: Possible causes, Dr. Kumar (Neurology), consultation time, booking prompt.
    # -------------------------------------------------------------
    print("\n[SCENARIO 1] English Symptom Query: 'I have severe headache and dizziness'")
    coord.conversation_state.clear()
    r1 = coord.process_query("I have severe headache and dizziness")
    print("\nAssistant Response:\n", r1["response"])
    assert "Possible Causes" in r1["response"], "Missing 'Possible Causes' in response"
    assert "Dr. Kumar" in r1["response"] or "Neurology" in r1["response"], "Missing Dr. Kumar/Neurology recommendation"
    assert "11:00 AM" in r1["response"], "Missing available time"
    print("✔ SCENARIO 1 PASSED: Symptom causes and Dr. Kumar recommended.")

    # -------------------------------------------------------------
    # SCENARIO 2: Telugu Transliterated Symptom Query (Skin Rash & Duradha)
    # Expected: Possible causes, Dr. Priya (Dermatology), consultation time, booking prompt.
    # -------------------------------------------------------------
    print("\n[SCENARIO 2] Telugu Symptom Query: 'naku skin rash and duradha ga undi'")
    coord.conversation_state.clear()
    r2 = coord.process_query("naku skin rash and duradha ga undi")
    print("\nAssistant Response:\n", r2["response"])
    assert "Possible Causes" in r2["response"], "Missing 'Possible Causes' in response"
    assert "Dr. Priya" in r2["response"] or "Dermatology" in r2["response"], "Missing Dr. Priya/Dermatology recommendation"
    assert "2:00 PM" in r2["response"], "Missing available time"
    print("✔ SCENARIO 2 PASSED: Telugu symptoms recognized, causes & Dr. Priya recommended.")

    # -------------------------------------------------------------
    # SCENARIO 3: Conversational Booking with Name & Phone Collection
    # Expected:
    # 1. User says "I want to book an appointment with Dr. Priya tomorrow" -> Asks for Name & Phone
    # 2. User provides "Yaswanth, 9876543210" -> Books or shows alternative slots
    # -------------------------------------------------------------
    print("\n[SCENARIO 3] Conversational Booking: Step-by-Step Name & Phone Collection")
    coord.conversation_state.clear()
    
    # Step 1: User requests booking
    t1 = coord.process_query("I want to book an appointment with Dr. Priya tomorrow")
    print("\nTurn 1 (Prompt for details):\n", t1["response"])
    assert coord.conversation_state.get("pending_action") == "WAITING_FOR_PATIENT_NAME"
    assert "name" in t1["response"].lower() and "phone" in t1["response"].lower()

    # Step 2: User provides Name and Phone
    t2 = coord.process_query("Yaswanth, phone 9876543210")
    print("\nTurn 2 (Prompt for time):\n", t2["response"])
    assert coord.conversation_state.get("pending_action") == "WAITING_FOR_TIME"

    # Step 3: User provides time
    t3 = coord.process_query("2:00 PM")
    print("\nTurn 3 (Booking Confirmation / Alternative Slot):\n", t3["response"])
    assert "successfully booked" in t3["response"].lower() or "unavailable" in t3["response"].lower()
    print("✔ SCENARIO 3 PASSED: Multi-turn Name, Phone, Time collection and booking processed.")

    # -------------------------------------------------------------
    # SCENARIO 4: Booking with Slot Conflict -> Alternative Slot Selection
    # -------------------------------------------------------------
    print("\n[SCENARIO 4] Slot Conflict & Alternative Available Slots")
    coord_alt = CoordinatorAgent()
    coord_alt.conversation_state.clear()

    # Pre-book 11:00 AM on 2026-08-25 for Dr. Kumar (doctor_id=3)
    coord_alt.book_appointment(
        patient_name="Existing Patient",
        phone="9988776655",
        doctor_id=3,
        date="2026-08-25",
        slot_time="11:00 AM"
    )

    # Now attempt booking the same busy slot (11:00 AM)
    coord_alt.conversation_state["pending_action"] = "WAITING_FOR_PATIENT_NAME"
    coord_alt.conversation_state["pending_booking"] = {
        "doctor_id": 3,
        "doctor_name": "Dr. Kumar",
        "department": "Neurology",
        "date": "2026-08-25",
        "slot_time": "11:00 AM"
    }

    # User provides Name and Phone for this busy slot
    alt_turn1 = coord_alt.handle_pending_action("Suresh Kumar, 9876543210")
    print("\nAlternative Slots Offered Response:\n", alt_turn1["response"])
    assert "unavailable" in alt_turn1["response"].lower()
    assert coord_alt.conversation_state.get("pending_action") == "WAITING_FOR_ALTERNATIVE_SLOT"

    # User selects an alternative slot dynamically
    alt_choice = coord_alt.conversation_state["pending_booking"]["alternative_slots"][0]["slot_time"]
    print(f"\nSelecting Alternative Slot: '{alt_choice}'")
    alt_turn2 = coord_alt.handle_pending_action(alt_choice)
    print("\nBooking Confirmation:\n", alt_turn2["response"])
    assert "successfully booked" in alt_turn2["response"].lower()
    assert alt_choice in alt_turn2["response"]
    print("✔ SCENARIO 4 PASSED: Alternative slot successfully offered, selected, and confirmed.")

    # -------------------------------------------------------------
    # SCENARIO 5: Single-Shot Full Booking Request
    # -------------------------------------------------------------
    print("\n[SCENARIO 5] Single-Shot Booking Request")
    coord_single = CoordinatorAgent()
    coord_single.conversation_state.clear()
    r_single = coord_single.process_query(
        "Book an appointment for Rahul Sharma, phone 9123456789 with Dr. Kumar for tomorrow at 11:00 AM"
    )
    print("\nSingle-Shot Response:\n", r_single["response"])
    assert "successfully booked" in r_single["response"].lower() or "unavailable" in r_single["response"].lower()
    print("✔ SCENARIO 5 PASSED: Single-shot booking executed.")

    print("\n" + "=" * 70)
    print("🎉 ALL USER REQUIREMENT SCENARIOS PASSED SUCCESSFULLY!")
    print("=" * 70)

if __name__ == "__main__":
    test_all_user_requirements()
