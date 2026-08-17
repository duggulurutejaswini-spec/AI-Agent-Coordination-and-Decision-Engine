import os
import smtplib
from email.message import EmailMessage
from dotenv import load_dotenv

load_dotenv()


def send_email(to_email, patient_name, doctor_name, department, date, time):

    sender = os.getenv("EMAIL_ADDRESS")
    password = os.getenv("EMAIL_PASSWORD")

    msg = EmailMessage()

    msg["Subject"] = "Appointment Confirmed - AI Healthcare"

    msg["From"] = sender
    msg["To"] = to_email

    msg.set_content(f"""
Hello {patient_name},

Your appointment has been confirmed.

Doctor      : {doctor_name}
Department  : {department}
Date        : {date}
Time        : {time}

Thank you for choosing AI Healthcare.

Regards,
AI Healthcare Hospital
""")

    if not sender or not password:
        print("Email notification skipped: EMAIL_ADDRESS or EMAIL_PASSWORD not configured.")
        return False

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
            smtp.login(sender, password)
            smtp.send_message(msg)
        print("Confirmation email sent successfully to", to_email)
        return True
    except Exception as e:
        print("Failed to send email notification:", e)
        return False