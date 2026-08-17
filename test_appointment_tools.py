from tools.appointment_tools import (
    get_doctor_slots,
    check_slot_availability,
    book_appointment
)


print("\n===== TEST 1: GET DOCTOR SLOTS =====")

slots = get_doctor_slots(1)

for slot in slots:
    print(slot)


print("\n===== TEST 2: CHECK SLOT =====")

result = check_slot_availability(
    doctor_id=1,
    slot_time="11:00 AM",
    appointment_date="2026-08-13"
)

print(result)


print("\n===== TEST 3: BOOK APPOINTMENT =====")

booking = book_appointment(
    patient_name="Tool Test Patient",
    phone="7777777777",
    doctor_id=1,
    appointment_date="2026-08-13",
    slot_time="11:00 AM"
)

print(booking)