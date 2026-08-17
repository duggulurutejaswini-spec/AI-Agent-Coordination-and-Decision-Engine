def create_confirmation_message(patient_name, doctor_name, date, time):
    """
    Create an appointment confirmation notification.
    """

    message = f"""
=========================================

Patient : {patient_name}
Doctor  : {doctor_name}
Date    : {date}
Time    : {time}

Thank you for booking with our hospital.

=========================================
"""

    return message

