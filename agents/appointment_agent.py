from datetime import datetime, date

from tools.appointment_tools import check_slot_availability
from tools.appointment_tools import book_appointment


class AppointmentAgent:

    def check_availability(self, doctor_id, slot_time, appointment_date):
        """
        Appointment Agent uses the custom Appointment Tool
        to check whether a doctor slot is available
        for a specific date.
        """

        result = check_slot_availability(
            doctor_id=doctor_id, slot_time=slot_time, appointment_date=appointment_date
        )

        print("Appointment Tool Result:", result)

        return result

    def find_alternative_slots(self, doctor_id, appointment_date):
        """
        Find available slots for a doctor on a specific date.
        """

        from tools.appointment_tools import get_alternative_slots

        result = get_alternative_slots(
            doctor_id=doctor_id, appointment_date=appointment_date
        )

        print("Alternative Slot Tool Result:", result)

        return result

    def book_appointment(self, patient_name, phone, doctor_id, date, slot_time):
        """
        Appointment Agent uses the custom Appointment Tool
        to book an appointment.
        """

        # =====================================================
        # STEP 0: Validate appointment date
        # =====================================================

        try:
            appointment_date = datetime.strptime(date, "%Y-%m-%d").date()

            today = datetime.now().date()

            if appointment_date < today:
                print(
                    f"Appointment rejected: {appointment_date} "
                    f"is a past date. Today is {today}."
                )

                return {
                    "success": False,
                    "message": "The requested appointment date has already passed. Please choose a future date.",
                    "alternative_slots": [],
                    "requires_user_choice": False,
                    "pending_booking": None,
                }

        except (ValueError, TypeError):
            print("Appointment rejected: Invalid appointment date.")

            return {
                "success": False,
                "message": "Invalid appointment date. Please provide a valid future date.",
                "alternative_slots": [],
                "requires_user_choice": False,
                "pending_booking": None,
            }

        # =====================================================
        # STEP 1: Check slot availability
        # =====================================================

        availability = check_slot_availability(
            doctor_id=doctor_id, slot_time=slot_time, appointment_date=date
        )

        print("Appointment Tool - Availability:", availability)

        if not availability["available"]:

            alternatives = self.find_alternative_slots(
                doctor_id=doctor_id, appointment_date=date
            )

            return {
                "success": False,
                "message": availability["message"],
                "alternative_slots": alternatives["alternative_slots"],
                "requires_user_choice": True,
                "pending_booking": {
                    "patient_name": patient_name,
                    "phone": phone,
                    "doctor_id": doctor_id,
                    "date": date,
                },
            }

        # =====================================================
        # STEP 2: Book appointment
        # =====================================================

        result = book_appointment(
            patient_name=patient_name,
            phone=phone,
            doctor_id=doctor_id,
            appointment_date=date,
            slot_time=slot_time,
        )

        print("Appointment Tool - Booking:", result)

        return result

    def cancel_appointment(self, appointment_id=None, patient_name=None, phone=None, doctor_name=None, appointment_date=None):
        """
        Appointment Agent uses the custom Appointment Tool
        to cancel a confirmed appointment.
        """
        from tools.appointment_tools import cancel_appointment
        return cancel_appointment(
            appointment_id=appointment_id,
            patient_name=patient_name,
            phone=phone,
            doctor_name=doctor_name,
            appointment_date=appointment_date,
        )

