from agents.appointment_agent import AppointmentAgent

agent = AppointmentAgent()

result = agent.book_appointment(
    "Tejaswini",
    "9876543210",
    1,
    "2026-07-28"
)

print(result)