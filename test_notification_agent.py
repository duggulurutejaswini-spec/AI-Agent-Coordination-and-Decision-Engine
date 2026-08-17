from agents.notification_agent import NotificationAgent


agent = NotificationAgent()


print("\n===================================")
print("TEST: NOTIFICATION AGENT + TOOL")
print("===================================")

message = agent.send_confirmation(
    patient_name="Test Patient",
    doctor_name="Dr. Ravi",
    date="2026-08-12",
    time="11:00 AM"
)

print("\nFinal Notification:")
print(message)