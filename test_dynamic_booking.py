from agents.coordinator_agent import CoordinatorAgent


agent = CoordinatorAgent()


query = (
    "Book Dr. Ravi for August 18 at 11:30 AM "
    "for Notification Test, phone 5555555555"
)


print("\n==========================================")
print("DYNAMIC APPOINTMENT BOOKING TEST")
print("==========================================")

print("\nUSER:", query)


# ------------------------------------
# STEP 1: Select Tool
# ------------------------------------

tool = agent.select_tool(query)

print("\nSelected Tool:", tool)


# ------------------------------------
# STEP 2: Execute Selected Tool
# ------------------------------------

result = agent.execute_selected_tool(
    tool,
    query
)


# ------------------------------------
# STEP 3: Final Result
# ------------------------------------

print("\n==========================================")
print("FINAL BOOKING RESULT")
print("==========================================")

print(result)