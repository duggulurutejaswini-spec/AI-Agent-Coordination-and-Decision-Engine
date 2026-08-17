from tools.history_tools import get_patient_history


print("\n===================================")
print("TEST: PATIENT HISTORY TOOL")
print("===================================")


history = get_patient_history("9999999999")


for appointment in history:
    print(appointment)