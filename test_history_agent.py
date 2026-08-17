from agents.history_agent import HistoryAgent


agent = HistoryAgent()


print("\n===================================")
print("TEST: HISTORY AGENT + CUSTOM TOOL")
print("===================================")

history = agent.get_patient_history("Test Patient")

print("\nFinal Result:")

for appointment in history:
    print(appointment)