from tools.notification_tools import create_confirmation_message


class NotificationAgent:

    def send_confirmation(self, patient_name, doctor_name, date, time):
        """
        Notification Agent uses the custom Notification Tool
        to create an appointment confirmation.
        """

        message = create_confirmation_message(
            patient_name=patient_name,
            doctor_name=doctor_name,
            date=date,
            time=time
        )

        print("Notification Tool Result:")
        print(message)

        return message