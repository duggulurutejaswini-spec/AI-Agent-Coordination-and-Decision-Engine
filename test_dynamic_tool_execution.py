from agents.coordinator_agent import CoordinatorAgent


agent = CoordinatorAgent()


test_cases = [
    "I need a cardiologist",
    "What are the symptoms of migraine?",
    "Show my previous appointments",
    "I have severe chest pain and difficulty breathing",
    "Hello"
]


print("\n==========================================")
print("DYNAMIC TOOL EXECUTION TEST")
print("==========================================")


for query in test_cases:

    print("\n------------------------------------------")
    print("USER:", query)

    tool = agent.select_tool(query)

    result = agent.execute_selected_tool(
        tool,
        query
    )

    print("\nRESULT:")
    print(result)