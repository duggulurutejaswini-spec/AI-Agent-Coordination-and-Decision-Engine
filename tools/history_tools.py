import sqlite3

DB_NAME = "database/hospital.db"

def get_patient_history(phone):
    """
    Retrieve appointment history for a patient
    using the patient's phone number.
    """
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT
            a.id AS appointment_id,
            p.name AS patient_name,
            p.phone AS phone,
            d.name AS doctor_name,
            d.department AS department,
            a.appointment_date,
            s.slot_time
        FROM appointments a

        JOIN patients p
            ON a.patient_id = p.id

        JOIN doctors d
            ON a.doctor_id = d.id

        JOIN doctor_slots s
            ON a.slot_id = s.id

        WHERE p.phone = ?

        ORDER BY a.appointment_date DESC
        """,
        (phone,)
    )

    appointments = cursor.fetchall()

    conn.close()

    return [dict(appointment) for appointment in appointments]

def get_patient_history_by_name(patient_name):
    """
    Retrieve appointment history using the patient's name.
    """
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT
            a.id AS appointment_id,
            p.name AS patient_name,
            p.phone AS phone,
            d.name AS doctor_name,
            d.department AS department,
            a.appointment_date,
            s.slot_time
        FROM appointments a

        JOIN patients p
            ON a.patient_id = p.id

        JOIN doctors d
            ON a.doctor_id = d.id

        JOIN doctor_slots s
            ON a.slot_id = s.id

        WHERE p.name = ?

        ORDER BY a.appointment_date DESC
        """,
        (patient_name,)
    )
    appointments = cursor.fetchall()
    conn.close()
    return [dict(appointment) for appointment in appointments]