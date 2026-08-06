class DoctorAgent:

    def recommend_doctor(self, doctors):

        if not doctors:
            return None

        # For now, recommend the first available doctor.
        # Later we can improve this based on experience,
        # availability, ratings, etc.
        return doctors[0]