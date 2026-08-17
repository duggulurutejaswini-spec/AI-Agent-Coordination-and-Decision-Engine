from agents.coordinator_agent import CoordinatorAgent

agent = CoordinatorAgent()


print("\n===================================")
print("STEP 1: USER STARTS BOOKING")
print("===================================")

result = agent.process_query("I want to book a cardiologist tomorrow")

print("\nBOT:")
print(result["response"])


print("\n===================================")
print("STEP 2: USER PROVIDES NAME")
print("===================================")

result = agent.process_query("Notification Test")

print("\nBOT:")
print(result["response"])


print("\n===================================")
print("STEP 3: USER PROVIDES PHONE")
print("===================================")

result = agent.process_query("5555555555")

print("\nBOT:")
print(result["response"])


print("\n===================================")
print("STEP 4: USER PROVIDES TIME")
print("===================================")

result = agent.process_query("11:00 AM")

print("\nBOT:")
print(result["response"])


print("\n===================================")
print("STEP 5: USER SELECTS ALTERNATIVE SLOT")
print("===================================")

result = agent.process_query("10:00 AM")

print("\nBOT:")
print(result["response"])


print("\n===================================")
print("FINAL RESULT")
print("===================================")

print(result)


print("\n===================================")
print("TEST: HISTORY REQUEST")
print("===================================")

result = agent.process_query("Show my previous appointments")

print("\nBOT:")
print(result["response"])
