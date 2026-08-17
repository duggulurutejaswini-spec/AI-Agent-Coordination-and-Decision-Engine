import sqlite3

conn = sqlite3.connect("database/hospital.db")
cursor = conn.cursor()

cursor.execute("""
    SELECT id, log_time, agent, action, status
    FROM logs
    ORDER BY id DESC
""")

logs = cursor.fetchall()

print("\n========== SYSTEM LOGS ==========\n")

for log in logs:
    print(log)

conn.close()
