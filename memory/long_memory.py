import sqlite3

DB_NAME = "database/hospital.db"


class LongTermMemory:

    def get_patient_history(self, patient):

        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()

        cursor.execute("""
        SELECT doctors.name,
               doctors.department,
               appointments.date,
               appointments.time
        FROM appointments
        JOIN doctors
        ON appointments.doctor_id = doctors.id
        WHERE appointments.patient_name = ?
        ORDER BY appointments.date DESC
        """, (patient,))

        history = cursor.fetchall()

        conn.close()

        return history