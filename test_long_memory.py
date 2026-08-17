from memory.long_memory import LongTermMemory

memory = LongTermMemory()

history = memory.get_patient_history(patient_name="Notification Test")

print("\n========== LONG-TERM MEMORY TEST ==========\n")

if history:

    for record in history:

        print("Patient:", record["patient_name"])
        print("Phone:", record["phone"])
        print("Doctor:", record["doctor_name"])
        print("Department:", record["department"])
        print("Date:", record["appointment_date"])
        print("Time:", record["slot_time"])
        print("-" * 40)

else:

    print("No previous appointments found.")
