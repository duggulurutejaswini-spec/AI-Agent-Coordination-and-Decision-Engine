from agents.planning_agent import PlanningAgent

agent = PlanningAgent()


test_queries = [
    "I have chest pain",
    "I want to book a cardiologist tomorrow",
    "Show my previous appointments",
]


for query in test_queries:

    print("\n===================================")
    print("USER QUERY:", query)
    print("===================================")

    plan = agent.create_plan(query)

    print("\nGENERATED PLAN:")
    print(plan)
