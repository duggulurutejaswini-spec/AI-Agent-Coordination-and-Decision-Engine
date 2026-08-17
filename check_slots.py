import sqlite3

conn = sqlite3.connect("database/hospital.db")
conn.row_factory = sqlite3.Row

cursor = conn.cursor()

cursor.execute("""
    SELECT
        a.id,
        a.doctor_id,
        a.appointment_date,
        a.slot_id,
        ds.slot_time
    FROM appointments a
    JOIN doctor_slots ds
        ON a.slot_id = ds.id
    WHERE a.doctor_id = 1
      AND a.appointment_date = '2026-08-17'
    ORDER BY ds.id
""")

rows = cursor.fetchall()

print("\nDr. Ravi Appointments on 2026-08-17:")

if not rows:
    print("NO APPOINTMENTS FOUND")
else:
    for row in rows:
        print(dict(row))

conn.close()
