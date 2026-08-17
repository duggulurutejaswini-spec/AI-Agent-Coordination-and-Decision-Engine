from agents.coordinator_agent import CoordinatorAgent


agent = CoordinatorAgent()


query = (
    "Book Dr. Ravi for August 18 at 11:30 AM "
    "for Notification Test, phone 5555555555"
)


print("\n==========================================")
print("BOOKING DETAIL EXTRACTION TEST")
print("==========================================")

print("\nUSER:", query)

details = agent.extract_booking_details(query)

print("\n========== FINAL DETAILS ==========")
print(details)