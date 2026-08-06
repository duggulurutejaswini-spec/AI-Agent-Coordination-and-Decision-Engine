import sqlite3


class HistoryAgent:

    def __init__(self):
        self.db = "database/hospital.db"

    def get_patient_history(self, patient_name):

        conn = sqlite3.connect(self.db)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        cursor.execute("""
            SELECT
                p.name,
                d.name AS doctor_name,
                d.department,
                a.appointment_date
            FROM appointments a
            JOIN patients p
                ON a.patient_id = p.id
            JOIN doctors d
                ON a.doctor_id = d.id
            WHERE p.name = ?
            ORDER BY a.appointment_date DESC
        """, (patient_name,))

        history = cursor.fetchall()

        conn.close()

        return history