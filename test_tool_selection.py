from agents.coordinator_agent import CoordinatorAgent


agent = CoordinatorAgent()


test_queries = [
    "I need a cardiologist",
    "Is Dr Ravi available tomorrow?",
    "I want to book an appointment",
    "Show my previous appointments",
    "What are the symptoms of migraine?",
    "I have severe chest pain and difficulty breathing",
    "Hello"
]


print("\n======================================")
print("INTELLIGENT TOOL SELECTION TEST")
print("======================================")


for query in test_queries:

    print("\n--------------------------------------")
    print("User Query:", query)

    tool = agent.select_tool(query)

    print("Selected Tool:", tool)