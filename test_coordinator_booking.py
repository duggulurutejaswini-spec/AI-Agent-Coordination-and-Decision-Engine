from agents.coordinator_agent import CoordinatorAgent

agent = CoordinatorAgent()


print("\n===================================")
print("TEST 1: BOOK UNAVAILABLE SLOT")
print("===================================")


result = agent.book_appointment(
    patient_name="Notification Test",
    phone="5555555555",
    doctor_id=1,
    date="2026-08-17",
    slot_time="11:30 AM",
)


print("\n========== FIRST RESULT ==========")
print(result)


# If the slot is unavailable, choose an alternative slot
if result.get("requires_user_choice"):

    print("\n===================================")
    print("TEST 2: USER SELECTS ALTERNATIVE SLOT")
    print("===================================")

    # Select the alternative slot returned by the system
    user_choice = "11:00 AM"

    print("User selected:", user_choice)

    # Try booking the selected alternative slot
    result = agent.book_appointment(
        patient_name="Notification Test",
        phone="5555555555",
        doctor_id=1,
        date="2026-08-17",
        slot_time=user_choice,
    )


print("\n===================================")
print("FINAL RESULT")
print("===================================")

print(result)
