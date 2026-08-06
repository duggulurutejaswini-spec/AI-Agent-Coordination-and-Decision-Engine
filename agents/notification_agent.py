class NotificationAgent:

    def send_confirmation(self, patient_name, doctor_name, date, time):
        message = f"""
=========================================
 Appointment Confirmed
=========================================

Patient : {patient_name}
Doctor  : {doctor_name}
Date    : {date}
Time    : {time}

Thank you for booking with our hospital.

=========================================
"""

        return message