from tools.history_tools import get_patient_history_by_name, get_patient_history


class HistoryAgent:

    def get_patient_history(self, patient_name=None, phone=None):
        """
        History Agent uses the custom History Tool
        to retrieve a patient's appointment history.
        """

        if phone:
            history = get_patient_history(phone)
        elif patient_name and patient_name.isdigit() and len(patient_name) == 10:
            history = get_patient_history(patient_name)
        elif patient_name:
            history = get_patient_history_by_name(patient_name)
        else:
            history = []

        print("History Tool Result:", history)

        return history