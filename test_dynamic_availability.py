from agents.coordinator_agent import CoordinatorAgent

agent = CoordinatorAgent()


query = "Is Dr. Ravi available on August 19 at 11:30 AM?"


print("\n==========================================")
print("DYNAMIC APPOINTMENT AVAILABILITY TEST")
print("==========================================")


print("\nUSER:", query)


# --------------------------------
# STEP 1: Select Tool
# --------------------------------

tool = agent.select_tool(query)

print("\nSelected Tool:", tool)


# --------------------------------
# STEP 2: Execute Selected Tool
# --------------------------------

result = agent.execute_selected_tool(tool, query)


# --------------------------------
# STEP 3: Final Result
# --------------------------------

print("\n========== FINAL RESULT ==========")
print(result)
