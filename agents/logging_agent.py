import sqlite3
import traceback
from datetime import datetime


class LoggingAgent:

    def __init__(self):
        self.db = "database/hospital.db"

    def log(
        self,
        agent,
        action,
        status="Success",
        details=None,
        latency=None
    ):
        """
        Store agent execution logs in SQLite.
        """

        conn = None

        try:
            conn = sqlite3.connect(self.db)
            cursor = conn.cursor()

            cursor.execute(
                        """
            INSERT INTO logs
            (
                log_time,
                agent,
                action,
                status
            )
            VALUES (?, ?, ?, ?)
        """,
                        (datetime.now().strftime("%Y-%m-%d %H:%M:%S"), agent, action, status),
                    )

            conn.commit()

        except Exception as e:
            print("Logging Error:", str(e))
            traceback.print_exc()

        finally:
            if conn:
                conn.close()

    def log_error(self, agent, action, error):

        self.log(
            agent=agent,
            action=action,
            status="Error",
            details=str(error)
        )

    def get_recent_logs(self, limit=50):

        conn = None

        try:
            conn = sqlite3.connect(self.db)
            conn.row_factory = sqlite3.Row

            cursor = conn.cursor()

            cursor.execute("""
                SELECT *
                FROM logs
                ORDER BY id DESC
                LIMIT ?
            """, (limit,))

            return [
                dict(row)
                for row in cursor.fetchall()
            ]

        except Exception as e:

            print("Failed to retrieve logs:", str(e))

            return []

        finally:
            if conn:
                conn.close()
    if __name__ == "__main__":

        conn = sqlite3.connect("database/hospital.db")
        cursor = conn.cursor()

        print("\n========== LOGS TABLE COLUMNS ==========")

        cursor.execute("PRAGMA table_info(logs)")

        columns = cursor.fetchall()

        for column in columns:
            print(column)

        conn.close()
