from agents.coordinator_agent import CoordinatorAgent

agent = CoordinatorAgent()


print("\n==========================================")
print("MULTI-TOOL ORCHESTRATION TEST")
print("==========================================")


# ============================================================
# STEP 1: ORIGINAL BOOKING REQUEST
# ============================================================

query = """I need a cardiologist and I want to book an appointment for Notification Test, phone 5555555555, on August 21"""

print("\nUSER:", query)

result = agent.execute_multiple_tools(query)

print("\n========== FIRST RESULT ==========")
print(result)


# ============================================================
# STEP 2: USER SELECTS AN ALTERNATIVE SLOT
# ============================================================

choice = "11:00 AM"

print("\nUSER:", choice)


result = agent.execute_multiple_tools(choice)

print("\n========== SECOND RESULT ==========")
print(result)
