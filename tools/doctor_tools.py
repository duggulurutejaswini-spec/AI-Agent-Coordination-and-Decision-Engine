import sqlite3

DB_NAME = "database/hospital.db"


def search_doctors_by_department(department):
    """
    Search doctors from the hospital database
    based on medical department.
    """

    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row

    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT
            id,
            name,
            department,
            available_time
        FROM doctors
        WHERE department = ?
        """,
        (department,)
    )

    doctors = cursor.fetchall()

    conn.close()

    return [dict(doctor) for doctor in doctors]


def get_doctor_by_id(doctor_id):
    """
    Retrieve a specific doctor using doctor ID.
    """

    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row

    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT
            id,
            name,
            department,
            available_time
        FROM doctors
        WHERE id = ?
        """,
        (doctor_id,)
    )

    doctor = cursor.fetchone()

    conn.close()

    if doctor:
        return dict(doctor)

    return None


def get_all_doctors():
    """
    Retrieve all doctors from the hospital database.
    """
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row

    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT
            id,
            name,
            department,
            available_time
        FROM doctors
        """
    )

    doctors = cursor.fetchall()

    conn.close()

    return [dict(doctor) for doctor in doctors]