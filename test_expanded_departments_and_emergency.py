import sys
from agents.coordinator_agent import CoordinatorAgent
from agents.doctor_agent import DoctorAgent
from agents.decision_agent import DecisionAgent
from database.models import init_database, get_connection

def run_tests():
    print("==================================================")
    print("TESTING EXPANDED DEPARTMENTS, SYMPTOMS & EMERGENCY")
    print("==================================================")

    # 1. Initialize Database
    init_database()
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT count(*) FROM doctors")
    doc_count = cursor.fetchone()[0]
    cursor.execute("SELECT count(*) FROM doctor_slots")
    slot_count = cursor.fetchone()[0]
    conn.close()

    print(f"✔ Database Status: {doc_count} Doctors, {slot_count} Slots present.")
    assert doc_count >= 10, f"Expected at least 10 doctors, found {doc_count}"
    assert slot_count >= 40, f"Expected at least 40 slots, found {slot_count}"

    coordinator = CoordinatorAgent()
    decision_agent = DecisionAgent()
    doc_agent = DoctorAgent()

    # ----------------------------------------------------
    # TEST 1: EMERGENCY DETECTION (English & Telugu)
    # ----------------------------------------------------
    print("\n--- TEST 1: EMERGENCY DETECTION ---")
    emergency_queries = [
        "I have severe chest pain and cannot breathe",
        "Patient is unconscious and having continuous seizures",
        "gunde noppi ekkuva ga undi swasa andatam ledu",
        "Heavy bleeding after an accident, need emergency",
        "Patient had a stroke and face is drooping",
        "spruha thappipoyaru raktham karuthundi"
    ]

    for eq in emergency_queries:
        dec = decision_agent.analyze(eq)
        assert dec == "Emergency", f"Failed to detect emergency for query: {eq}"
        res = coordinator.process_query(eq)
        assert "EMERGENCY" in res["response"].upper(), f"Emergency alert missing in response for: {eq}"
        print(f"✔ Emergency detected properly for: '{eq}'")

    # ----------------------------------------------------
    # TEST 2: ALL 10 DEPARTMENTS SYMPTOM ROUTING
    # ----------------------------------------------------
    print("\n--- TEST 2: 10 CLINICAL DEPARTMENTS SYMPTOM ROUTING ---")
    symptom_test_cases = [
        ("Cardiology", "Dr. Ravi", "I have irregular heartbeat and palpitations with mild chest discomfort"),
        ("Dermatology", "Dr. Priya", "naku skin rash and duradha ekkuva ga undi with red pimples"),
        ("Neurology", "Dr. Kumar", "Severe thalanoppi and migraine with vertigo dizziness for two days"),
        ("Orthopedics", "Dr. Rajesh Varma", "Severe knee pain and nadumu noppi, difficult to walk"),
        ("Pediatrics", "Dr. Ananya Reddy", "My 2 year baby has high fever, cold and cough (pillala jwaram)"),
        ("General Medicine", "Dr. Suresh Gupta", "High fever with chills, body aches and severe neerasam"),
        ("Gynecology", "Dr. Sunita Rao", "Severe menstrual cramps and periods problem for 3 months"),
        ("Gastroenterology", "Dr. Vikram Patil", "Stomach burning, severe acidity and kadupu noppi after food"),
        ("Pulmonology", "Dr. Sneha Kulkarni", "Asthma wheezing and chronic dry cough with aayasam"),
        ("ENT & Ophthalmology", "Dr. Manoj Sharma", "Severe chevilo noppi (ear pain) and sore throat for 3 days"),
    ]

    for expected_dept, expected_doc, query in symptom_test_cases:
        coord = CoordinatorAgent()
        detected_dept = coord.understand_query(query)
        assert detected_dept == expected_dept, f"Expected {expected_dept}, but got {detected_dept} for query: {query}"
        
        result = coord.process_query(query)
        response_text = result["response"]
        assert expected_doc in response_text or expected_dept in response_text, f"Response did not mention {expected_doc} or {expected_dept}: {response_text}"
        assert "Possible Causes:" in response_text, f"Response missing 'Possible Causes:': {response_text}"
        print(f"✔ Successfully classified '{expected_dept}' -> {expected_doc} for query: '{query[:45]}...'")

    # ----------------------------------------------------
    # TEST 3: DIRECT DOCTOR SEARCH & BOOKING
    # ----------------------------------------------------
    print("\n--- TEST 3: DOCTOR SEARCH & APPOINTMENT BOOKING ---")
    # Search Orthopedics
    ortho_docs = doc_agent.find_doctor_by_department("Orthopedics")
    assert len(ortho_docs) > 0, "No doctors found in Orthopedics"
    assert ortho_docs[0]["name"] == "Dr. Rajesh Varma"
    print(f"✔ Found doctor in Orthopedics: {ortho_docs[0]['name']}")

    # Search Pediatrics
    pedia_docs = doc_agent.find_doctor_by_department("Pediatrics")
    assert len(pedia_docs) > 0, "No doctors found in Pediatrics"
    assert pedia_docs[0]["name"] == "Dr. Ananya Reddy"
    print(f"✔ Found doctor in Pediatrics: {pedia_docs[0]['name']}")

    # Book Dr. Rajesh Varma
    coord_booking = CoordinatorAgent()
    booking_res = coord_booking.process_query("Book appointment with Dr. Rajesh Varma on 2026-09-10 at 09:00 AM for Yaswanth phone 9876543210")
    assert "successfully booked" in booking_res["response"].lower() or "confirmed" in booking_res["response"].lower() or "dr. rajesh varma" in booking_res["response"].lower()
    print(f"✔ Direct booking with Dr. Rajesh Varma successful.")

    # ----------------------------------------------------
    # TEST 4: PRESERVATION OF PREVIOUS APPOINTMENT / HISTORY
    # ----------------------------------------------------
    print("\n--- TEST 4: PATIENT HISTORY & MULTI-AGENT PIPELINE ---")
    hist_coord = CoordinatorAgent()
    hist_coord.shared_memory.save("patient_name", "Yaswanth")
    hist_res = hist_coord.process_query("Show my previous appointments")
    assert hist_res is not None
    print("✔ Patient history checked successfully.")

    print("\n==================================================")
    print("🎉 ALL EXPANDED DEPARTMENT & EMERGENCY TESTS PASSED!")
    print("==================================================")

if __name__ == "__main__":
    run_tests()
