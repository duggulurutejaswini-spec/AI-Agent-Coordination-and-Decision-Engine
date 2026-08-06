from agents.coordinator_agent import CoordinatorAgent

agent = CoordinatorAgent()

print("Searching for Cardiology Doctors...\n")

doctors = agent.find_doctor("Cardiology")

for doctor in doctors:
    print(
        doctor["name"],
        doctor["department"],
        doctor["available_time"]
    )