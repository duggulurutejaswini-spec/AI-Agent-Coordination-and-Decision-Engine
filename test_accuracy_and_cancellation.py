import sys
import sqlite3
from agents.coordinator_agent import CoordinatorAgent
from tools.appointment_tools import book_appointment, cancel_appointment
from database.models import get_connection

def test_accuracy_and_cancellation():
    print("==================================================================")
    print("TESTING ACCURACY (DOCTOR REQUESTS VS SYMPTOMS) & CANCELLATION")
    print("==================================================================")

    coord = CoordinatorAgent()

    # ----------------------------------------------------------------
    # TEST 1: DIRECT SPECIALIST REQUESTS (SHOULD NOT SHOW "Possible Causes")
    # ----------------------------------------------------------------
    print("\n--- TEST 1: DIRECT SPECIALIST REQUESTS (CLEAN ACCURACY) ---")
    direct_requests = [
        ("I need a cardiologist.", "Dr. Ravi", "Cardiology"),
        ("I want to consult a dermatologist.", "Dr. Priya", "Dermatology"),
        ("Show me an ENT doctor.", "Dr. Manoj Sharma", "ENT & Ophthalmology"),
        ("I need an orthopedist.", "Dr. Rajesh Varma", "Orthopedics"),
        ("I want to see a pediatrician.", "Dr. Ananya Reddy", "Pediatrics"),
    ]

    for req, exp_doc, exp_dept in direct_requests:
        res = coord.process_query(req)
        resp_text = res["response"]
        print(f"\nUser Query: '{req}'")
        print(f"Assistant Response Snippet:\n{resp_text[:120]}...")
        
        # Must recommend the specialist
        assert exp_doc in resp_text or exp_dept in resp_text, f"Expected {exp_doc} in response: {resp_text}"
        # Must NOT include Possible Causes for pure doctor request
        assert "Possible Causes:" not in resp_text, f"Did NOT expect 'Possible Causes:' in response for direct doctor request '{req}', but found it!\nFull response: {resp_text}"
        print(f"✔ Clean doctor recommendation without unnecessary possible causes for: '{req}'")

    # ----------------------------------------------------------------
    # TEST 2: ACTUAL SYMPTOM QUERIES (MUST SHOW "Possible Causes")
    # ----------------------------------------------------------------
    print("\n--- TEST 2: SYMPTOM QUERIES (MUST INCLUDE CLINICAL CAUSES) ---")
    symptom_queries = [
        ("I have mild palpitations and heart fluttering after drinking coffee", "Dr. Ravi", "Cardiology"),
        ("naku skin rash and duradha ga undi with red pimples", "Dr. Priya", "Dermatology"),
        ("Severe knee pain and nadumu noppi for 3 days", "Dr. Rajesh Varma", "Orthopedics"),
    ]


    for sym_query, exp_doc, exp_dept in symptom_queries:
        res = coord.process_query(sym_query)
        resp_text = res["response"]
        print(f"\nSymptom Query: '{sym_query}'")
        # Must contain Possible Causes
        assert "Possible Causes:" in resp_text, f"Expected 'Possible Causes:' in response for symptom query '{sym_query}', but missing: {resp_text}"
        assert exp_doc in resp_text or exp_dept in resp_text, f"Expected {exp_doc} in response: {resp_text}"
        print(f"✔ Clinical causes and specialist recommendation verified for: '{sym_query[:40]}...'")

    # ----------------------------------------------------------------
    # TEST 3: APPOINTMENT BOOKING & CANCELLATION FLOW
    # ----------------------------------------------------------------
    print("\n--- TEST 3: APPOINTMENT BOOKING & CANCELLATION VIA CHAT ---")
    
    # Clean up prior test data
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM appointments WHERE appointment_date IN ('2026-09-15', '2026-09-20')")
    conn.commit()
    conn.close()

    # 1. Book an appointment
    book_res = book_appointment(
        patient_name="Suresh Kumar",
        phone="9876501234",
        doctor_id=4,  # Dr. Rajesh Varma
        appointment_date="2026-09-15",
        slot_time="09:00 AM"
    )
    assert book_res["success"] is True, f"Failed to book test appointment: {book_res}"
    appt_id = book_res["appointment_id"]
    print(f"✔ Test appointment booked with ID #{appt_id}")


    # Verify in DB
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM appointments WHERE id = ?", (appt_id,))
    row = cursor.fetchone()
    assert row is not None, "Appointment not found in DB"
    conn.close()

    # 2. Cancel via Coordinator Chat Query
    cancel_query = f"Cancel my appointment with Dr. Rajesh Varma for Suresh Kumar phone 9876501234"
    cancel_chat_res = coord.process_query(cancel_query)
    print("Cancel Response:", cancel_chat_res["response"])
    assert "cancelled successfully" in cancel_chat_res["response"].lower() or "slot has been released" in cancel_chat_res["response"].lower()

    # Verify deleted from DB
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM appointments WHERE id = ?", (appt_id,))
    row_after = cursor.fetchone()
    conn.close()
    assert row_after is None, "Appointment was not deleted after cancellation"
    print(f"✔ Appointment #{appt_id} successfully cancelled and removed from DB via chat.")

    # 3. Test Direct Cancellation Tool by ID
    book_res2 = book_appointment(
        patient_name="Ramesh Patel",
        phone="9876505678",
        doctor_id=2,  # Dr. Priya
        appointment_date="2026-09-20",
        slot_time="2:00 PM"
    )
    appt_id2 = book_res2["appointment_id"]
    direct_cancel = cancel_appointment(appointment_id=appt_id2)
    assert direct_cancel["success"] is True
    print(f"✔ Direct cancellation tool by ID #{appt_id2} successful.")

    print("\n==================================================================")
    print("🎉 ALL ACCURACY & CANCELLATION TESTS PASSED PERFECTLY!")
    print("==================================================================")

if __name__ == "__main__":
    test_accuracy_and_cancellation()
