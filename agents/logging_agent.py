import sqlite3
from datetime import datetime


class LoggingAgent:

    def __init__(self):
        self.db = "database/hospital.db"

    def log(self, agent, action, status="Success"):

        conn = sqlite3.connect(self.db)
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO logs
            (log_time, agent, action, status)
            VALUES (?, ?, ?, ?)
        """, (
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            agent,
            action,
            status
        ))

        conn.commit()
        conn.close()