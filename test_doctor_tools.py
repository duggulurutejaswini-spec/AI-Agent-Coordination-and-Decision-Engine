from tools.doctor_tools import search_doctors_by_department
from tools.doctor_tools import get_doctor_by_id


print("\n===== TEST 1: SEARCH DOCTORS =====")

doctors = search_doctors_by_department("Cardiology")

for doctor in doctors:
    print(doctor)


print("\n===== TEST 2: GET DOCTOR =====")

doctor = get_doctor_by_id(1)

print(doctor)