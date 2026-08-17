import sqlite3

conn = sqlite3.connect("database/hospital.db")

cursor = conn.cursor()

cursor.execute("""
    SELECT *
    FROM logs
    ORDER BY id DESC
""")

logs = cursor.fetchall()

for log in logs:
    print(log)

conn.close()
