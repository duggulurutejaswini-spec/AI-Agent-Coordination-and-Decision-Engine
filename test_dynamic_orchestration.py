from agents.coordinator_agent import CoordinatorAgent

agent = CoordinatorAgent()

# Simulate known patient
agent.shared_memory.save("patient_name", "Notification Test")

query = "Show my previous appointments"

print("\nUSER:", query)

tool = agent.select_tool(query)

print("\nPrimary Tool:", tool)

result = agent.execute_selected_tool(tool, query)

print("\n========== DYNAMIC WORKFLOW ==========")
print(result)

