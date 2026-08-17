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
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS doctors (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        department TEXT NOT NULL,
        available_time TEXT NOT NULL
    )
    """)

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
    # Logging table migration
    try:
        cursor.execute("ALTER TABLE logs ADD COLUMN details TEXT")
    except sqlite3.OperationalError:
        pass

    try:
        cursor.execute("ALTER TABLE logs ADD COLUMN latency REAL")
    except sqlite3.OperationalError:
        pass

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
            slot_id INTEGER,
            FOREIGN KEY(patient_id) REFERENCES patients(id),
            FOREIGN KEY(doctor_id) REFERENCES doctors(id),
            FOREIGN KEY(slot_id) REFERENCES doctor_slots(id)
        )
    """)

    conn.commit()
    conn.close()
SAMPLE_DOCTORS = [
    ("Dr. Ravi", "Cardiology", "10:00 AM"),
    ("Dr. Priya", "Dermatology", "2:00 PM"),
    ("Dr. Kumar", "Neurology", "11:00 AM"),
    ("Dr. Rajesh Varma", "Orthopedics", "09:00 AM"),
    ("Dr. Ananya Reddy", "Pediatrics", "03:00 PM"),
    ("Dr. Suresh Gupta", "General Medicine", "08:30 AM"),
    ("Dr. Sunita Rao", "Gynecology", "01:00 PM"),
    ("Dr. Vikram Patil", "Gastroenterology", "04:00 PM"),
    ("Dr. Sneha Kulkarni", "Pulmonology", "12:00 PM"),
    ("Dr. Manoj Sharma", "ENT & Ophthalmology", "05:00 PM"),
]

SAMPLE_DOCTOR_SLOTS = {
    "Dr. Ravi": ["10:00 AM", "10:30 AM", "11:00 AM", "11:30 AM"],
    "Dr. Priya": ["2:00 PM", "2:30 PM", "3:00 PM", "3:30 PM"],
    "Dr. Kumar": ["11:00 AM", "11:30 AM", "12:00 PM", "12:30 PM"],
    "Dr. Rajesh Varma": ["09:00 AM", "09:30 AM", "10:00 AM", "10:30 AM"],
    "Dr. Ananya Reddy": ["03:00 PM", "03:30 PM", "04:00 PM", "04:30 PM"],
    "Dr. Suresh Gupta": ["08:30 AM", "09:00 AM", "09:30 AM", "10:00 AM"],
    "Dr. Sunita Rao": ["01:00 PM", "01:30 PM", "02:00 PM", "02:30 PM"],
    "Dr. Vikram Patil": ["04:00 PM", "04:30 PM", "05:00 PM", "05:30 PM"],
    "Dr. Sneha Kulkarni": ["12:00 PM", "12:30 PM", "01:00 PM", "01:30 PM"],
    "Dr. Manoj Sharma": ["05:00 PM", "05:30 PM", "06:00 PM", "06:30 PM"],
}


def insert_sample_doctors():
    conn = get_connection()
    cursor = conn.cursor()

    for name, dept, time_slot in SAMPLE_DOCTORS:
        cursor.execute("SELECT id FROM doctors WHERE name=?", (name,))
        row = cursor.fetchone()
        if not row:
            cursor.execute(
                "INSERT INTO doctors (name, department, available_time) VALUES (?, ?, ?)",
                (name, dept, time_slot),
            )

    conn.commit()
    conn.close()


def insert_sample_slots():
    conn = get_connection()
    cursor = conn.cursor()

    for name, slots in SAMPLE_DOCTOR_SLOTS.items():
        cursor.execute("SELECT id FROM doctors WHERE name=?", (name,))
        doc = cursor.fetchone()
        if doc:
            doc_id = doc["id"]
            for slot_time in slots:
                cursor.execute(
                    "SELECT id FROM doctor_slots WHERE doctor_id=? AND slot_time=?",
                    (doc_id, slot_time),
                )
                if not cursor.fetchone():
                    cursor.execute(
                        "INSERT INTO doctor_slots (doctor_id, slot_time) VALUES (?, ?)",
                        (doc_id, slot_time),
                    )

    conn.commit()
    conn.close()


def init_database():
    create_tables()
    insert_sample_doctors()
    insert_sample_slots()


if __name__ == "__main__":
    init_database()

