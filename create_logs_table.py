import sqlite3

conn = sqlite3.connect("database/hospital.db")
cursor = conn.cursor()

cursor.execute("""
    CREATE TABLE IF NOT EXISTS logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        log_time TEXT NOT NULL,
        agent TEXT NOT NULL,
        action TEXT NOT NULL,
        status TEXT NOT NULL
    )
""")

conn.commit()
conn.close()

print("Logs table created successfully.")
