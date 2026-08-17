from tools.doctor_tools import search_doctors_by_department
from tools.doctor_tools import get_doctor_by_id
from tools.doctor_tools import get_all_doctors


class DoctorAgent:

    def recommend_doctor(self, doctors):

        if not doctors:
            return None

        # Recommend the first available doctor
        return doctors[0]

    def get_doctor(self, doctor_id):
        """
        Retrieve a specific doctor using doctor ID
        through the custom Doctor Tool.
        """

        doctor = get_doctor_by_id(doctor_id)

        print("Doctor Tool Result:", doctor)

        return doctor

    def get_all_doctors(self):
        """
        Retrieve all doctors through the custom Doctor Tool.
        """
        doctors = get_all_doctors()
        return doctors

    def find_doctor_by_department(self, department):
        """
        Find doctors in a department through the custom Doctor Tool.
        """
        doctors = search_doctors_by_department(department)
        return doctors