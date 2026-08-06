from flask import Flask, render_template, request
import sqlite3
from datetime import datetime
from utils.email_sender import send_email
from flask import jsonify

from agents.coordinator_agent import CoordinatorAgent

app = Flask(__name__)

DB_NAME = "database/hospital.db"

coordinator = CoordinatorAgent()



def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


# ---------------- Home ---------------- #

@app.route("/")
def home():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM doctors")
    doctors = cursor.fetchall()

    conn.close()

    return render_template("index.html", doctors=doctors)


# ---------------- Book Page ---------------- #

@app.route("/book/<int:doctor_id>")
def book_page(doctor_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM doctors WHERE id=?", (doctor_id,))
    doctor = cursor.fetchone()

    cursor.execute("""
    SELECT *
    FROM doctor_slots
    WHERE doctor_id=?
    ORDER BY slot_time
    """, (doctor_id,))
    slots = cursor.fetchall()
    print("Doctor ID:", doctor_id)
    print("Slots:", [dict(slot) for slot in slots])

    conn.close()


    return render_template("book.html",doctor=doctor,slots=slots)


# ---------------- Confirm Booking ---------------- #

@app.route("/confirm", methods=["POST"])
def confirm():

    patient_name = request.form["patient_name"].strip()
    phone = request.form["phone"].strip()
    email = request.form["email"].strip()
    doctor_id = int(request.form["doctor_id"])
    slot_id = int(request.form["slot_id"])
    date = request.form["date"]

    print("Selected Slot:", slot_id)

    if not (phone.isdigit() and len(phone)==10 and phone[0] in "6789"):
        return "Invalid phone number."

    selected_date = datetime.strptime(date,"%Y-%m-%d").date()

    if selected_date < datetime.today().date():
        return "Appointment date cannot be in the past."

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM doctors WHERE id=?",
        (doctor_id,)
    )
    doctor = cursor.fetchone()

    cursor.execute(
        "SELECT slot_time FROM doctor_slots WHERE id=?",
        (slot_id,)
    )

    selected_slot = cursor.fetchone()["slot_time"]

    conn.close()

    result = coordinator.book_appointment(
        patient_name,
        phone,
        doctor_id,
        date,
        slot_id
    )

    if result != "Appointment booked successfully!":
        return result

    message = coordinator.send_confirmation(
        patient_name,
        doctor["name"],
        date,
        selected_slot
    )

    send_email(
        email,
        patient_name,
        doctor["name"],
        doctor["department"],
        date,
        selected_slot
    )

    return render_template(
        "confirmation.html",
        message=message
    )

# ---------------- View Appointments ---------------- #

@app.route("/appointments")
def appointments():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            patients.name AS patient,
            doctors.name AS doctor,
            doctors.department AS department,
            appointments.appointment_date AS date,
            doctor_slots.slot_time AS time
        FROM appointments
        JOIN patients
            ON appointments.patient_id = patients.id
        JOIN doctors
            ON appointments.doctor_id = doctors.id
        JOIN doctor_slots
            ON appointments.slot_id = doctor_slots.id
        ORDER BY appointments.id DESC
    """)

    appointments = cursor.fetchall()

    conn.close()

    return render_template(
        "appointments.html",
        appointments=appointments
    )
@app.route("/chat", methods=["GET", "POST"])
def chat():

    response = ""
    history = []
    research = ""      # <-- ADD THIS LINE
    activities=[]

    if request.method == "POST":

        query = request.form["query"].strip()

        print("USER INPUT RECEIVED:", query)

        result = coordinator.process_query(query)

        print("Finished process_query")

        response = result["response"]
        history = result["history"]
        research = result["research"]
        activities = result["activities"]

    return render_template(
        "chat.html",
        response=response,
        history=history,
        research=research,
        activities=activities
    )
@app.route("/api/query", methods=["POST"])
def api_query():

    query = request.json.get("query", "")

    result = coordinator.process_query(query)

    return jsonify(result)
@app.route("/api/doctors")
def api_doctors():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM doctors")

    doctors = cursor.fetchall()

    conn.close()

    return jsonify([dict(row) for row in doctors])
@app.route("/api/appointments")
def api_appointments():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            patients.name AS patient,
            doctors.name AS doctor,
            doctors.department,
            appointments.appointment_date
        FROM appointments
        JOIN patients
        ON appointments.patient_id = patients.id
        JOIN doctors
        ON appointments.doctor_id = doctors.id
    """)

    rows = cursor.fetchall()

    conn.close()

    return jsonify([dict(row) for row in rows])
@app.route("/dashboard")
def dashboard():

    conn = get_connection()
    cursor = conn.cursor()

    # Total Doctors
    cursor.execute("SELECT COUNT(*) FROM doctors")
    total_doctors = cursor.fetchone()[0]
    # AI Queries Today
    cursor.execute("""
    SELECT COUNT(*)
    FROM logs
    WHERE agent='Coordinator'
    AND action='Workflow Completed'
    AND DATE(log_time)=DATE('now')
    """)
    ai_queries_today = cursor.fetchone()[0]
    # Total Patients
    cursor.execute("SELECT COUNT(*) FROM patients")
    total_patients = cursor.fetchone()[0]

    # Total Appointments
    cursor.execute("SELECT COUNT(*) FROM appointments")
    total_appointments = cursor.fetchone()[0]
    # Emergency Cases
    cursor.execute("""
    SELECT COUNT(*)
    FROM logs
    WHERE action='Emergency Detected'
    """)
    emergency_cases = cursor.fetchone()[0]
    # ---------------- Last AI Recommendation ----------------
    cursor.execute("""
    SELECT action
    FROM logs
    WHERE action LIKE 'Recommended%'
    ORDER BY id DESC
    LIMIT 1
    """)
    row = cursor.fetchone()
    if row:
        last_recommendation = row["action"]
    else:
        last_recommendation = "No Recommendation Yet"
    # Department-wise appointments
    cursor.execute("""
        SELECT doctors.department,
               COUNT(*) as total
        FROM appointments
        JOIN doctors
        ON appointments.doctor_id = doctors.id
        GROUP BY doctors.department
    """)

    rows = cursor.fetchall()
    cursor.execute("""
    SELECT
    patients.name AS patient,
    doctors.name AS doctor,
    doctors.department AS department,
    appointments.appointment_date AS date
    FROM appointments
    JOIN patients
    ON appointments.patient_id = patients.id
    JOIN doctors
    ON appointments.doctor_id = doctors.id
    ORDER BY appointments.id DESC
    LIMIT 5
    """)
    cursor.execute("""
    SELECT
        doctors.name AS doctor,
        doctor_slots.slot_time,
        doctor_slots.is_booked
    FROM doctor_slots
    JOIN doctors
    ON doctor_slots.doctor_id = doctors.id
    ORDER BY doctors.name, doctor_slots.slot_time
    """)

    slot_status = cursor.fetchall()

    recent_appointments = cursor.fetchall()

    conn.close()

    departments = []
    counts = []

    for row in rows:
        departments.append(row["department"])
        counts.append(row["total"])
    return render_template(
        "dashboard.html",
        total_doctors=total_doctors,
        total_patients=total_patients,
        total_appointments=total_appointments,
        ai_queries_today=ai_queries_today,
        emergency_cases=emergency_cases,
        last_recommendation=last_recommendation,
        recent_appointments=recent_appointments,
        departments=departments,
        counts=counts,
        slot_status=slot_status
    )

if __name__ == "__main__":
    app.run(debug=True)