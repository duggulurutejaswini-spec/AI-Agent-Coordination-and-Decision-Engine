import sqlite3

conn = sqlite3.connect("database/hospital.db")
cursor = conn.cursor()

try:
    cursor.execute("""
    ALTER TABLE appointments
    ADD COLUMN slot_id INTEGER
    """)
    conn.commit()
    print("✅ slot_id column added successfully.")
except Exception as e:
    print("Error:", e)

conn.close()