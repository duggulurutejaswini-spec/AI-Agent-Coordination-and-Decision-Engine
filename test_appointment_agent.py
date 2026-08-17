from agents.appointment_agent import AppointmentAgent


agent = AppointmentAgent()


print("\n===================================")
print("TEST 1: CHECK AVAILABLE SLOT")
print("===================================")

availability = agent.check_availability(
    doctor_id=1,
    slot_time="11:30 AM",
    appointment_date="2026-08-14"
)

print("Availability Result:")
print(availability)


print("\n===================================")
print("TEST 2: BOOK APPOINTMENT")
print("===================================")

booking = agent.book_appointment(
    patient_name="Agent Test Patient",
    phone="6666666666",
    doctor_id=1,
    date="2026-08-14",
    slot_time="11:30 AM"
)

print("Booking Result:")
print(booking)