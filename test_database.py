import sqlite3

DB_NAME = "database/hospital.db"

conn = sqlite3.connect(DB_NAME)
cursor = conn.cursor()

print("\n===== DOCTORS TABLE =====")

cursor.execute("PRAGMA table_info(doctors)")

for column in cursor.fetchall():
    print(column)


print("\n===== DOCTOR SLOTS TABLE =====")

cursor.execute("PRAGMA table_info(doctor_slots)")

for column in cursor.fetchall():
    print(column)


print("\n===== PATIENTS TABLE =====")

cursor.execute("PRAGMA table_info(patients)")

for column in cursor.fetchall():
    print(column)


print("\n===== APPOINTMENTS TABLE =====")

cursor.execute("PRAGMA table_info(appointments)")

for column in cursor.fetchall():
    print(column)

conn.close()