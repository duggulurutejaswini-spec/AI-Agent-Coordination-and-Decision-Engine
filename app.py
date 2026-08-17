from flask import Flask, render_template, request, jsonify
import sqlite3
from datetime import datetime
from utils.email_sender import send_email

from agents.coordinator_agent import CoordinatorAgent
from werkzeug.exceptions import HTTPException
from agents.logging_agent import LoggingAgent

app = Flask(__name__)

DB_NAME = "database/hospital.db"

coordinator = CoordinatorAgent()
logger = LoggingAgent()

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
        patient_name=patient_name,
        phone=phone,
        doctor_id=doctor_id,
        date=date,
        slot_time=selected_slot
    )

    if not result.get("success"):
        return result.get("message", "Appointment could not be booked.")

    message = coordinator.send_confirmation(
        patient_name,
        doctor["name"],
        date,
        selected_slot
    )

    try:
        send_email(
            email,
            patient_name,
            doctor["name"],
            doctor["department"],
            date,
            selected_slot
        )
    except Exception as e:
        print("Email sending failed:", e)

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
            appointments.id AS id,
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


@app.route("/cancel/<int:appointment_id>", methods=["GET", "POST"])
def cancel_appointment_route(appointment_id):
    from tools.appointment_tools import cancel_appointment
    result = cancel_appointment(appointment_id=appointment_id)
    if result.get("success"):
        logger.log("Appointment Agent", f"Appointment #{appointment_id} Cancelled", "Success")
        message = f"Appointment #{appointment_id} has been cancelled successfully. The slot is now available."
    else:
        message = result.get("message", "Appointment cancellation failed.")
    return render_template("confirmation.html", message=message)


@app.route("/api/appointments/cancel", methods=["POST"])
def api_cancel_appointment():
    data = request.get_json(silent=True) or {}
    appointment_id = data.get("appointment_id")
    phone = data.get("phone")
    patient_name = data.get("patient_name")
    from tools.appointment_tools import cancel_appointment
    result = cancel_appointment(appointment_id=appointment_id, patient_name=patient_name, phone=phone)
    return jsonify(result)

@app.route("/chat", methods=["GET", "POST"])
def chat():

    response = ""
    history = []
    research = ""
    activities = []

    if request.method == "POST":

        query = request.form.get("query", "").strip()

        if query:

            print("USER INPUT RECEIVED:", query)

            result = coordinator.process_query(query)

            print("Finished process_query")
            print("RESULT:", result)

            response = result.get(
                "response",
                "Sorry, I could not process your request."
            )

            history = result.get("history", [])

            research = result.get("research", "")

            activities = result.get("activities", [])

    return render_template(
        "chat.html",
        response=response,
        history=history,
        research=research,
        activities=activities
    )


@app.route("/api/query", methods=["POST"])
def api_query():

    data = request.get_json(silent=True) or {}

    query = data.get("query", "").strip()

    if not query:
        return jsonify({
            "response": "Please enter a message.",
            "history": [],
            "research": "",
            "activities": []
        })

    print("API USER INPUT:", query)

    result = coordinator.process_query(query)

    return jsonify({
        "response": result.get(
            "response",
            "Sorry, I could not process your request."
        ),
        "history": result.get("history", []),
        "research": result.get("research", ""),
        "activities": result.get("activities", [])
    })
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
    recent_appointments = cursor.fetchall()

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

    cursor.execute("SELECT * FROM doctors ORDER BY id")
    doctors_list = cursor.fetchall()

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
        slot_status=slot_status,
        doctors=doctors_list
    )



# ====================================================
# ENTERPRISE REST API LAYER (Module 5)
# ====================================================

@app.route("/api/docs")
def api_docs_page():
    """Interactive Enterprise API Documentation & Playground."""
    return render_template("api_docs.html")


@app.route("/api/health")
def api_health():
    """Health check endpoint."""
    return jsonify({
        "status": "healthy",
        "service": "AI Agent Coordination & Decision Engine",
        "version": "2.0.0",
        "timestamp": datetime.now().isoformat()
    })


@app.route("/api/agents")
def api_agents():
    """List all specialized agents and their capabilities."""
    agents = [
        {"name": "CoordinatorAgent", "role": "Master Orchestrator", "description": "Orchestrates multi-agent pipelines, resolves state, delegates queries", "status": "Active"},
        {"name": "PlanningAgent", "role": "Workflow Planner", "description": "Deconstructs patient query into ordered multi-agent execution steps", "status": "Active"},
        {"name": "DecisionAgent", "role": "Emergency Triaging", "description": "Performs fast-path clinical risk assessment and detects medical emergencies", "status": "Active"},
        {"name": "AnalysisAgent", "role": "Decision Intelligence", "description": "Multi-criteria doctor comparison, symptom severity scoring, and trade-off synthesis", "status": "Active"},
        {"name": "ResearchAgent", "role": "Medical Knowledge", "description": "Generates evidence-based medical causes and departmental rationale", "status": "Active"},
        {"name": "DoctorAgent", "role": "Specialist Directory", "description": "Matches patient requirements with specialist profiles and departments", "status": "Active"},
        {"name": "AppointmentAgent", "role": "Slot & Booking Manager", "description": "Manages doctor schedule availability, detects conflicts, and executes bookings", "status": "Active"},
        {"name": "NotificationAgent", "role": "Patient Communication", "description": "Dispatches confirmation messages, SMS alerts, and email notifications", "status": "Active"},
        {"name": "HistoryAgent", "role": "Longitudinal Memory", "description": "Retrieves historical consultations and longitudinal patient records", "status": "Active"},
        {"name": "LoggingAgent", "role": "Audit & Telemetry", "description": "Records all agent actions, state transitions, and execution telemetry to database", "status": "Active"}
    ]
    return jsonify({"success": True, "count": len(agents), "agents": agents})


@app.route("/api/agents/status")
def api_agents_status():
    """Get live memory stack and coordinator state."""
    return jsonify({
        "success": True,
        "shared_memory": coordinator.shared_memory.get_all(),
        "short_memory_length": len(coordinator.short_memory.history()),
        "pending_action": coordinator.conversation_state.get("pending_action"),
        "pending_booking": coordinator.conversation_state.get("pending_booking", {})
    })


@app.route("/api/workflow/execute", methods=["POST"])
def api_workflow_execute():
    """
    Execute end-to-end multi-agent workflow with full execution telemetry.
    """
    import time
    data = request.get_json(silent=True) or {}
    query = data.get("query", "").strip()

    if not query:
        return jsonify({
            "success": False,
            "error": "Query parameter is required."
        }), 400

    start_time = time.time()
    result = coordinator.process_query(query)
    latency = round(time.time() - start_time, 3)

    return jsonify({
        "success": True,
        "query": query,
        "response": result.get("response", ""),
        "activities": result.get("activities", []),
        "research": result.get("research", ""),
        "history": result.get("history", []),
        "latency_seconds": latency,
        "timestamp": datetime.now().isoformat()
    })


@app.route("/api/tools/execute", methods=["POST"])
def api_tools_execute():
    """
    Direct execution of custom enterprise tools.
    """
    data = request.get_json(silent=True) or {}
    tool_name = data.get("tool", "").strip().upper()
    query = data.get("query", "").strip()

    if not tool_name:
        return jsonify({"success": False, "error": "Tool name is required."}), 400

    result = coordinator.execute_selected_tool(tool_name, query or tool_name)
    return jsonify({"success": True, "tool": tool_name, "result": result})


@app.route("/api/doctors")
def api_doctors():
    """Retrieve all doctors."""
    from tools.doctor_tools import get_all_doctors
    docs = get_all_doctors()
    return jsonify({"success": True, "count": len(docs), "doctors": docs})


@app.route("/api/doctors/<int:doctor_id>")
def api_doctor_detail(doctor_id):
    """Retrieve a single doctor profile."""
    from tools.doctor_tools import get_doctor_by_id
    doc = get_doctor_by_id(doctor_id)
    if not doc:
        return jsonify({"success": False, "error": "Doctor not found"}), 404
    return jsonify({"success": True, "doctor": doc})


@app.route("/api/slots/<int:doctor_id>")
def api_slots(doctor_id):
    """Retrieve available slots for a doctor with optional date filter."""
    date = request.args.get("date", datetime.now().strftime("%Y-%m-%d"))
    from tools.appointment_tools import find_alternative_slots
    slots_res = find_alternative_slots(doctor_id, date)
    return jsonify({"success": True, "doctor_id": doctor_id, "date": date, "available_slots": slots_res.get("alternative_slots", [])})


@app.route("/api/appointments/book", methods=["POST"])
def api_book_appointment():
    """Structured direct appointment booking endpoint."""
    data = request.get_json(silent=True) or {}
    patient_name = data.get("patient_name", "").strip()
    phone = data.get("phone", "").strip()
    doctor_id = data.get("doctor_id")
    date = data.get("date", "").strip()
    slot_time = data.get("slot_time", "").strip()
    email = data.get("email", "").strip()

    if not (patient_name and phone and doctor_id and date and slot_time):
        return jsonify({"success": False, "error": "Missing required booking fields (patient_name, phone, doctor_id, date, slot_time)"}), 400

    try:
        doctor_id = int(doctor_id)
    except ValueError:
        return jsonify({"success": False, "error": "doctor_id must be an integer"}), 400

    result = coordinator.book_appointment(
        patient_name=patient_name,
        phone=phone,
        doctor_id=doctor_id,
        date=date,
        slot_time=slot_time
    )

    if result.get("success") and email:
        try:
            from tools.doctor_tools import get_doctor_by_id
            doc = get_doctor_by_id(doctor_id)
            doc_name = doc["name"] if doc else "Doctor"
            doc_dept = doc["department"] if doc else "General"
            send_email(email, patient_name, doc_name, doc_dept, date, slot_time)
        except Exception as e:
            print("Email notification error:", e)

    return jsonify({"success": result.get("success", False), "booking_details": result})


@app.route("/api/history")
def api_history():
    """Query patient longitudinal history."""
    phone = request.args.get("phone", "").strip()
    name = request.args.get("name", "").strip()

    if phone:
        from tools.history_tools import get_patient_history
        records = get_patient_history(phone)
    elif name:
        from tools.history_tools import get_patient_history_by_name
        records = get_patient_history_by_name(name)
    else:
        return jsonify({"success": False, "error": "Either 'phone' or 'name' query parameter is required."}), 400

    return jsonify({"success": True, "count": len(records), "history": records})


@app.route("/api/logs")
def api_logs():
    """Query system logs with optional filters."""
    agent = request.args.get("agent", "").strip()
    status = request.args.get("status", "").strip()
    limit = int(request.args.get("limit", 50))

    conn = get_connection()
    cursor = conn.cursor()

    query = "SELECT * FROM logs"
    conditions = []
    params = []

    if agent:
        conditions.append("agent = ?")
        params.append(agent)
    if status:
        conditions.append("status = ?")
        params.append(status)

    if conditions:
        query += " WHERE " + " AND ".join(conditions)

    query += " ORDER BY id DESC LIMIT ?"
    params.append(limit)

    cursor.execute(query, tuple(params))
    rows = cursor.fetchall()
    conn.close()

    return jsonify({"success": True, "count": len(rows), "logs": [dict(r) for r in rows]})


@app.route("/api/analytics/metrics")
def api_analytics_metrics():
    """Real-time system telemetry and analytics metrics."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM doctors")
    total_doctors = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM patients")
    total_patients = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM appointments")
    total_appointments = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM logs WHERE agent='Coordinator' AND action='Workflow Completed' AND DATE(log_time)=DATE('now')")
    ai_queries_today = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM logs WHERE action='Emergency Detected'")
    emergency_cases = cursor.fetchone()[0]

    cursor.execute("SELECT doctors.department, COUNT(*) as total FROM appointments JOIN doctors ON appointments.doctor_id = doctors.id GROUP BY doctors.department")
    dept_rows = cursor.fetchall()

    cursor.execute("SELECT agent, COUNT(*) as total FROM logs GROUP BY agent ORDER BY total DESC")
    agent_rows = cursor.fetchall()

    cursor.execute("SELECT * FROM logs ORDER BY id DESC LIMIT 10")
    recent_logs = cursor.fetchall()

    conn.close()

    return jsonify({
        "success": True,
        "metrics": {
            "total_doctors": total_doctors,
            "total_patients": total_patients,
            "total_appointments": total_appointments,
            "ai_queries_today": ai_queries_today,
            "emergency_cases": emergency_cases,
            "departments": [dict(r) for r in dept_rows],
            "agent_activity": [dict(r) for r in agent_rows],
            "recent_logs": [dict(r) for r in recent_logs]
        }
    })


@app.route("/api/workflow/evaluate")
def api_workflow_evaluate():
    """Trigger or return benchmark evaluation metrics."""
    from utils.workflow_evaluator import WorkflowEvaluator
    evaluator = WorkflowEvaluator()

    scenarios = [
        {"name": "Emergency Triage", "query": "Chest pain and shortness of breath", "is_emergency": True, "dept": "Cardiology"},
        {"name": "Dermatology Query", "query": "Skin rash and pimples", "is_emergency": False, "dept": "Dermatology"},
        {"name": "Neurology Query", "query": "Severe migraine and headache", "is_emergency": False, "dept": "Neurology"}
    ]
    for sc in scenarios:
        evaluator.evaluate_workflow(sc["name"], sc["query"], coordinator.process_query, expected_department=sc["dept"], is_emergency=sc["is_emergency"])

    return jsonify({"success": True, "evaluation": evaluator.get_summary_metrics()})


@app.errorhandler(400)
def bad_request(error):

    logger.log_error("API", "Bad Request", error)

    return jsonify({"success": False, "error": "Invalid request."}), 400


@app.errorhandler(404)
def not_found(error):

    logger.log("API", "Resource Not Found", "Error", details=str(request.path))

    return jsonify({"success": False, "error": "Resource not found."}), 404


@app.errorhandler(sqlite3.Error)
def database_error(error):

    logger.log_error("Database", "Database Operation Failed", error)

    return jsonify({"success": False, "error": "A database error occurred."}), 500


@app.errorhandler(Exception)
def handle_unexpected_error(error):

    if isinstance(error, HTTPException):
        return error

    logger.log_error("System", "Unexpected Application Error", error)

    return (
        jsonify(
            {
                "success": False,
                "error": "An unexpected error occurred. Please try again.",
            }
        ),
        500,
    )


if __name__ == "__main__":
    app.run(debug=True)
