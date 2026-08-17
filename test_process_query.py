from agents.coordinator_agent import CoordinatorAgent

agent = CoordinatorAgent()


# =====================================
# TEST 1: SYMPTOM QUERY
# =====================================

print("\n===================================")
print("TEST 1: SYMPTOM QUERY")
print("===================================")

result = agent.process_query("I have chest pain")

print("\nFINAL RESULT:")
print(result)


# =====================================
# TEST 2: BOOKING QUERY
# =====================================

print("\n===================================")
print("TEST 2: BOOKING QUERY")
print("===================================")

result = agent.process_query("I want to book a cardiologist tomorrow")

print("\nFINAL RESULT:")
print(result)


# =====================================
# TEST 3: HISTORY QUERY
# =====================================

print("\n===================================")
print("TEST 3: HISTORY QUERY")
print("===================================")

result = agent.process_query("Show my previous appointments")

print("\nFINAL RESULT:")
print(result)
