import sqlite3

DB_NAME = "database/hospital.db"

conn = sqlite3.connect(DB_NAME)
conn.row_factory = sqlite3.Row
cursor = conn.cursor()

cursor.execute("SELECT * FROM doctor_slots WHERE doctor_id = 2")

rows = cursor.fetchall()

for row in rows:
    print(dict(row))

conn.close()