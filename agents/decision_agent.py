class DecisionAgent:

    def __init__(self):
        self.emergency_keywords = [
            "chest pain",
            "difficulty breathing",
            "breathing difficulty",
            "heart attack",
            "severe bleeding",
            "unconscious",
            "stroke",
            "can't breathe",
            "heavy bleeding",
            "loss of consciousness"
        ]

    def analyze(self, query):
        query = query.lower()
        emergency_keywords = [
            "heart attack",
            "difficulty breathing",
            "can't breathe",
            "unconscious",
            "heavy bleeding",
            "stroke",
            "severe chest pain"
        ]

        for keyword in emergency_keywords:
            if keyword in query:
                return "Emergency"

        return "Normal"