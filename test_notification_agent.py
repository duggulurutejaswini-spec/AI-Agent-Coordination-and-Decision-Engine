from agents.notification_agent import NotificationAgent

agent = NotificationAgent()

message = agent.send_confirmation(
    "Tejaswini",
    "Dr. Ravi",
    "2026-07-28",
    "10:00 AM"
)

print(message)
