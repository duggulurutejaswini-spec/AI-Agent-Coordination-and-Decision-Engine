import sqlite3


DB_NAME = "database/hospital.db"


def get_doctor_slots(doctor_id):
    """
    Get all slots for a doctor.
    """

    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row

    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT
            id,
            doctor_id,
            slot_time,
            is_booked
        FROM doctor_slots
        WHERE doctor_id = ?
        """,
        (doctor_id,)
    )

    slots = cursor.fetchall()

    conn.close()

    return [dict(slot) for slot in slots]


def check_slot_availability(doctor_id, slot_time, appointment_date):
    """
    Check whether a particular doctor slot is available
    for a specific date.
    """

    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row

    cursor = conn.cursor()

    # Find the requested slot
    cursor.execute(
        """
        SELECT
            id,
            doctor_id,
            slot_time
        FROM doctor_slots
        WHERE doctor_id = ?
        AND slot_time = ?
        """,
        (doctor_id, slot_time)
    )

    slot = cursor.fetchone()

    if slot is None:
        conn.close()

        return {
            "available": False,
            "message": "Slot does not exist."
        }

    # Check whether this exact slot is booked
    # for this exact appointment date
    cursor.execute(
        """
        SELECT id
        FROM appointments
        WHERE doctor_id = ?
        AND appointment_date = ?
        AND slot_id = ?
        """,
        (
            doctor_id,
            appointment_date,
            slot["id"]
        )
    )

    appointment = cursor.fetchone()

    conn.close()

    if appointment is not None:
        return {
            "available": False,
            "message": "Slot is already booked for this date."
        }

    return {
        "available": True,
        "slot_id": slot["id"],
        "doctor_id": slot["doctor_id"],
        "slot_time": slot["slot_time"],
        "appointment_date": appointment_date,
        "message": "Slot is available."
    }


def find_alternative_slots(doctor_id, appointment_date):
    """
    Find all available slots for a doctor on a specific date.
    """

    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row

    cursor = conn.cursor()

    # Get all slots belonging to this doctor
    cursor.execute(
        """
        SELECT
            id,
            doctor_id,
            slot_time
        FROM doctor_slots
        WHERE doctor_id = ?
        ORDER BY slot_time
        """,
        (doctor_id,),
    )

    slots = cursor.fetchall()

    alternatives = []

    for slot in slots:

        # Check whether this slot is already booked
        # on the requested date
        cursor.execute(
            """
            SELECT id
            FROM appointments
            WHERE doctor_id = ?
            AND appointment_date = ?
            AND slot_id = ?
            """,
            (doctor_id, appointment_date, slot["id"]),
        )

        appointment = cursor.fetchone()

        # If no appointment exists, slot is available
        if appointment is None:

            alternatives.append(
                {
                    "slot_id": slot["id"],
                    "doctor_id": slot["doctor_id"],
                    "slot_time": slot["slot_time"],
                    "appointment_date": appointment_date,
                }
            )

    conn.close()

    return {
        "success": True,
        "doctor_id": doctor_id,
        "appointment_date": appointment_date,
        "alternative_slots": alternatives,
    }


def book_appointment(
    patient_name,
    phone,
    doctor_id,
    appointment_date,
    slot_time
):
    """
    Book an appointment after checking
    doctor, date, and slot availability.
    """

    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row

    cursor = conn.cursor()

    # -----------------------------------------
    # 1. Find the requested doctor slot
    # -----------------------------------------

    cursor.execute(
        """
        SELECT
            id,
            doctor_id,
            slot_time
        FROM doctor_slots
        WHERE doctor_id = ?
        AND slot_time = ?
        """,
        (
            doctor_id,
            slot_time
        )
    )

    slot = cursor.fetchone()

    if slot is None:
        conn.close()

        return {
            "success": False,
            "message": "Selected slot does not exist."
        }

    # -----------------------------------------
    # 2. Check date-specific availability
    # -----------------------------------------

    cursor.execute(
        """
        SELECT id
        FROM appointments
        WHERE doctor_id = ?
        AND appointment_date = ?
        AND slot_id = ?
        """,
        (
            doctor_id,
            appointment_date,
            slot["id"]
        )
    )

    existing_appointment = cursor.fetchone()

    if existing_appointment is not None:
        conn.close()

        return {
            "success": False,
            "message": "Doctor is already booked for this slot on this date."
        }

    # -----------------------------------------
    # 3. Find existing patient
    # -----------------------------------------

    cursor.execute(
        """
        SELECT id
        FROM patients
        WHERE phone = ?
        """,
        (phone,)
    )

    patient = cursor.fetchone()

    if patient:
        patient_id = patient["id"]

    else:
        cursor.execute(
            """
            INSERT INTO patients
            (
                name,
                phone
            )
            VALUES (?, ?)
            """,
            (
                patient_name,
                phone
            )
        )

        patient_id = cursor.lastrowid

    # -----------------------------------------
    # 4. Create appointment
    # -----------------------------------------

    cursor.execute(
        """
        INSERT INTO appointments
        (
            patient_id,
            doctor_id,
            appointment_date,
            slot_id
        )
        VALUES (?, ?, ?, ?)
        """,
        (
            patient_id,
            doctor_id,
            appointment_date,
            slot["id"]
        )
    )

    appointment_id = cursor.lastrowid

    # -----------------------------------------
    # 5. Do NOT permanently mark the slot booked
    # -----------------------------------------
    #
    # is_booked is not used for date-specific
    # availability anymore.
    #
    # The appointments table determines whether
    # the slot is booked for a particular date.
    #

    conn.commit()
    conn.close()

    return {
        "success": True,
        "appointment_id": appointment_id,
        "patient_id": patient_id,
        "doctor_id": doctor_id,
        "appointment_date": appointment_date,
        "slot_id": slot["id"],
        "slot_time": slot_time,
        "message": "Appointment booked successfully."
    }


def get_alternative_slots(doctor_id, appointment_date):
    """
    Find all slots that are available for a doctor
    on a specific appointment date.
    """

    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row

    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT
            ds.id,
            ds.slot_time
        FROM doctor_slots ds
        WHERE ds.doctor_id = ?
        AND ds.id NOT IN (
            SELECT a.slot_id
            FROM appointments a
            WHERE a.doctor_id = ?
            AND a.appointment_date = ?
        )
        ORDER BY ds.id
        """,
        (
            doctor_id,
            doctor_id,
            appointment_date,
        ),
    )

    rows = cursor.fetchall()

    conn.close()

    alternatives = []

    for row in rows:
        alternatives.append({"slot_id": row["id"], "slot_time": row["slot_time"]})

    print("\n========== ALTERNATIVE SLOTS ==========")
    print(alternatives)

    return {
        "success": True,
        "doctor_id": doctor_id,
        "appointment_date": appointment_date,
        "alternative_slots": alternatives,
    }


def cancel_appointment(appointment_id=None, patient_name=None, phone=None, doctor_name=None, appointment_date=None):
    """
    Cancel a confirmed appointment and release the doctor slot.
    """
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    if appointment_id:
        cursor.execute(
            """
            SELECT a.id, p.name as patient_name, p.phone, d.name as doctor_name, d.department, a.appointment_date, s.slot_time
            FROM appointments a
            JOIN patients p ON a.patient_id = p.id
            JOIN doctors d ON a.doctor_id = d.id
            JOIN doctor_slots s ON a.slot_id = s.id
            WHERE a.id = ?
            """,
            (appointment_id,)
        )
        appt = cursor.fetchone()
        if not appt:
            conn.close()
            return {"success": False, "message": f"Appointment #{appointment_id} not found."}

        cursor.execute("DELETE FROM appointments WHERE id=?", (appointment_id,))
        conn.commit()
        conn.close()
        return {
            "success": True,
            "message": f"Appointment #{appointment_id} for {appt['patient_name']} with {appt['doctor_name']} on {appt['appointment_date']} at {appt['slot_time']} has been cancelled successfully.",
            "appointment": dict(appt),
        }

    query = """
        SELECT a.id, p.name as patient_name, p.phone, d.name as doctor_name, d.department, a.appointment_date, s.slot_time
        FROM appointments a
        JOIN patients p ON a.patient_id = p.id
        JOIN doctors d ON a.doctor_id = d.id
        JOIN doctor_slots s ON a.slot_id = s.id
        WHERE 1=1
    """
    params = []
    if phone:
        query += " AND p.phone = ?"
        params.append(phone)
    elif patient_name:
        query += " AND LOWER(p.name) LIKE ?"
        params.append(f"%{patient_name.lower().strip()}%")

    if doctor_name:
        query += " AND LOWER(d.name) LIKE ?"
        params.append(f"%{doctor_name.lower().strip()}%")
    if appointment_date:
        query += " AND a.appointment_date = ?"
        params.append(appointment_date)

    query += " ORDER BY a.id DESC LIMIT 1"
    cursor.execute(query, tuple(params))
    appt = cursor.fetchone()

    if not appt:
        conn.close()
        return {"success": False, "message": "No matching appointment was found to cancel."}


    appt_id = appt["id"]
    cursor.execute("DELETE FROM appointments WHERE id=?", (appt_id,))
    conn.commit()
    conn.close()

    return {
        "success": True,
        "message": f"Appointment #{appt_id} for {appt['patient_name']} with {appt['doctor_name']} ({appt['department']}) on {appt['appointment_date']} at {appt['slot_time']} has been cancelled successfully.",
        "appointment": dict(appt),
    }


def debug_doctor_slots(doctor_id, appointment_date):

    conn = sqlite3.connect(DB_NAME)

    cursor = conn.cursor()

    print("\n========== ALL DOCTOR SLOTS ==========")

    cursor.execute(
        """
        SELECT
            id,
            doctor_id,
            slot_time,
            is_booked
        FROM doctor_slots
        WHERE doctor_id = ?
        """,
        (doctor_id,),
    )

    slots = cursor.fetchall()

    for slot in slots:
        print(slot)

    print("\n========== APPOINTMENTS FOR DATE ==========")

    cursor.execute(
        """
        SELECT
            id,
            doctor_id,
            appointment_date,
            slot_id
        FROM appointments
        WHERE doctor_id = ?
        AND appointment_date = ?
        """,
        (doctor_id, appointment_date),
    )

    appointments = cursor.fetchall()

    for appointment in appointments:
        print(appointment)

    conn.close()


if __name__ == "__main__":
    debug_doctor_slots(doctor_id=1, appointment_date="2026-08-21")

