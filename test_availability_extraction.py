from agents.coordinator_agent import CoordinatorAgent

agent = CoordinatorAgent()


query = "Is Dr. Ravi available on August 18 at 11:30 AM?"


print("\n==========================================")
print("AVAILABILITY DETAIL EXTRACTION TEST")
print("==========================================")

print("\nUSER:", query)


details = agent.extract_availability_details(query)


print("\n========== FINAL DETAILS ==========")
print(details)
