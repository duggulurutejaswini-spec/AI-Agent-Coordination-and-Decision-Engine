import sqlite3

DB_NAME = "database/hospital.db"


def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def create_tables():
    conn = get_connection()
    cursor = conn.cursor()

    # Doctors Table
    # Doctor Time Slots Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS doctor_slots(
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      doctor_id INTEGER,
      slot_time TEXT,
      is_booked INTEGER DEFAULT 0,
      FOREIGN KEY(doctor_id) REFERENCES doctors(id)
    )
    """)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS logs(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        log_time TEXT,
        agent TEXT,
        action TEXT,
        status TEXT
    )
    """)

    # Patients Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS patients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            phone TEXT NOT NULL
        )
    """)

    # Appointments Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS appointments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id INTEGER,
            doctor_id INTEGER,
            appointment_date TEXT,
            FOREIGN KEY(patient_id) REFERENCES patients(id),
            FOREIGN KEY(doctor_id) REFERENCES doctors(id)
        )
    """)

    conn.commit()
    conn.close()
def insert_sample_doctors():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM doctors")
    count = cursor.fetchone()[0]

    if count == 0:
        doctors = [
            ("Dr. Ravi", "Cardiology", "10:00 AM"),
            ("Dr. Priya", "Dermatology", "2:00 PM"),
            ("Dr. Kumar", "Neurology", "11:00 AM")
        ]

        cursor.executemany(
            "INSERT INTO doctors (name, department, available_time) VALUES (?, ?, ?)",
            doctors
        )

        conn.commit()

    conn.close()
def insert_sample_slots():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM doctor_slots")
    count = cursor.fetchone()[0]

    if count == 0:

        slots = [

            # Doctor 1
            (1, "10:00 AM"),
            (1, "10:30 AM"),
            (1, "11:00 AM"),
            (1, "11:30 AM"),

            # Doctor 2
            (2, "2:00 PM"),
            (2, "2:30 PM"),
            (2, "3:00 PM"),
            (2, "3:30 PM"),

            # Doctor 3
            (3, "11:00 AM"),
            (3, "11:30 AM"),
            (3, "12:00 PM"),
            (3, "12:30 PM")

        ]

        cursor.executemany(
            """
            INSERT INTO doctor_slots
            (doctor_id, slot_time)
            VALUES (?,?)
            """,
            slots
        )

        conn.commit()

    conn.close()
if __name__ == "__main__":
    create_tables()
    insert_sample_doctors()
    insert_sample_slots()