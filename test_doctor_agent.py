from agents.doctor_agent import DoctorAgent

agent = DoctorAgent()

print("All Doctors")
print("----------------")

doctors = agent.get_all_doctors()

for doctor in doctors:
    print(
        doctor["name"],
        "-",
        doctor["department"],
        "-",
        doctor["available_time"]
    )

print("\nSearching for Cardiology\n")

result = agent.find_doctor_by_department("Cardiology")

for doctor in result:
    print(
        doctor["name"],
        "-",
        doctor["available_time"]
    )