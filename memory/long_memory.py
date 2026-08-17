import sqlite3

DB_NAME = "database/hospital.db"


class LongTermMemory:

    def get_patient_history(self, patient_name=None, phone=None):

        conn = sqlite3.connect(DB_NAME)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        query = """
            SELECT
                patients.id AS patient_id,
                patients.name AS patient_name,
                patients.phone AS phone,
                doctors.name AS doctor_name,
                doctors.department AS department,
                appointments.appointment_date AS appointment_date,
                doctor_slots.slot_time AS slot_time

            FROM appointments

            JOIN patients
                ON appointments.patient_id = patients.id

            JOIN doctors
                ON appointments.doctor_id = doctors.id

            LEFT JOIN doctor_slots
                ON appointments.slot_id = doctor_slots.id
        """

        conditions = []
        values = []

        if patient_name:
            conditions.append("patients.name = ?")
            values.append(patient_name)

        if phone:
            conditions.append("patients.phone = ?")
            values.append(phone)

        if conditions:
            query += " WHERE " + " AND ".join(conditions)

        query += """
            ORDER BY appointments.appointment_date DESC
        """

        cursor.execute(query, values)

        history = cursor.fetchall()

        conn.close()

        return [dict(record) for record in history]
