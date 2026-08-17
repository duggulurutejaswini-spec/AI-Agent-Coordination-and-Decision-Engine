import inspect
from agents.coordinator_agent import CoordinatorAgent

print("\n====================================")
print("COORDINATOR FILE BEING USED")
print("====================================")

print(inspect.getfile(CoordinatorAgent))

print("\n====================================")
print("AVAILABLE METHODS")
print("====================================")

print(hasattr(CoordinatorAgent, "select_tool"))
print(hasattr(CoordinatorAgent, "execute_selected_tool"))