import sqlite3

DB_NAME = "database/hospital.db"

conn = sqlite3.connect(DB_NAME)
cursor = conn.cursor()

cursor.execute("""
UPDATE doctor_slots
SET is_booked = 0
WHERE doctor_id = 2
""")

print("Rows updated:", cursor.rowcount)

conn.commit()
conn.close()

print("Done")