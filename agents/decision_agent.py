class DecisionAgent:

    def __init__(self):
        self.emergency_keywords = [
            # Cardiac / Cardiovascular
            "heart attack",
            "cardiac arrest",
            "severe chest pain",
            "chest pain",
            "chest pressure",
            "crushing chest pain",
            "gunde noppi",
            "gundello manta thivramga",
            "heart fail",

            # Respiratory / Airway
            "difficulty breathing",
            "breathing difficulty",
            "can't breathe",
            "cannot breathe",
            "shortness of breath",
            "breathless",
            "choking",
            "gasping for air",
            "swasa andatam ledu",
            "swasa andakapovadam",
            "swasa kastam",
            "severe asthma attack",
            "asphyxia",

            # Neurological / Cerebrovascular
            "stroke",
            "brain stroke",
            "paralysis",
            "facial drooping",
            "unconscious",
            "loss of consciousness",
            "spruha thappipoyaru",
            "spruha ledu",
            "unresponsive",
            "seizure",
            "seizures",
            "fits vachindi",
            "sudden collapse",
            "coma",

            # Hemorrhage / Trauma / Poison / Critical
            "heavy bleeding",
            "severe bleeding",
            "massive bleeding",
            "bleeding heavily",
            "raktham ekkuva karuthundi",
            "coughing blood",
            "vomiting blood",
            "raktham vachindi",
            "severe head injury",
            "major trauma",
            "poisoning",
            "poison",
            "toxic ingestion",
            "mandhu thagesaru",
            "anaphylaxis",
            "anaphylactic",
            "severe burn",
            "electric shock",
            "urgent hospital kavali",
            "call ambulance",
            "emergency triage",
        ]

    def analyze(self, query):
        if not query:
            return "Normal"

        q = query.lower().strip()

        for keyword in self.emergency_keywords:
            if keyword in q:
                return "Emergency"

        return "Normal"