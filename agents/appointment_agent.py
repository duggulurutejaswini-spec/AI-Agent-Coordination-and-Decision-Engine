import sqlite3

DB_NAME = "database/hospital.db"


class AppointmentAgent:

    def book_appointment(self, patient_name, phone, doctor_id, date, slot_id):
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()

        # Check whether this slot is already booked
        cursor.execute("""
            SELECT is_booked
            FROM doctor_slots
            WHERE id=?
        """, (slot_id,))

        slot = cursor.fetchone()
        print("Slot Record:", slot)

        if slot is None:
            conn.close()
            return "Invalid slot selected."
        if slot[0] == 1:
            conn.close()
            return "This time slot is already booked."
        # Insert patient
        cursor.execute("""
            INSERT INTO patients(name, phone)
            VALUES(?, ?)
        """, (patient_name, phone))

        patient_id = cursor.lastrowid

        # Insert appointment
        cursor.execute("""
            INSERT INTO appointments
            (patient_id, doctor_id, appointment_date, slot_id)
            VALUES (?, ?, ?, ?)
        """, (patient_id, doctor_id, date, slot_id))

        # Mark slot as booked
        cursor.execute("""
            UPDATE doctor_slots
            SET is_booked = 1
            WHERE id = ?
        """, (slot_id,))

        conn.commit()
        conn.close()

        return "Appointment booked successfully!"