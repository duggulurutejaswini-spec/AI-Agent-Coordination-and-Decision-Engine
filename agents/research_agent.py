import sqlite3
from config import llm
from langchain_core.prompts import PromptTemplate


class ResearchAgent:

    def __init__(self):
        self.db = "database/hospital.db"

    # -----------------------------
    # Get Doctors from Database
    # -----------------------------
    def get_doctors(self, department):
        conn = sqlite3.connect(self.db)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM doctors WHERE department=?",
            (department,)
        )
        doctors = cursor.fetchall()
        conn.close()
        return doctors

    # -----------------------------
    # AI Medical Research
    # -----------------------------
    def research(self, query, department):
        prompt = PromptTemplate(
            input_variables=["query", "department"],
            template="""
            You are an AI Medical Research Agent for a hospital.
            Patient Query: {query}
            Department: {department}

            Provide a clear, clinical summary in this EXACT format:

            Possible Causes:
            • Cause 1
            • Cause 2
            • Cause 3

            Reason:
            One to two clear sentences explaining why this department is recommended.

            Maximum 60 words.
            """
        )

        try:
            response = llm.invoke(
                prompt.format(
                    query=query,
                    department=department
                )
            )

            if isinstance(response.content, list):
                res_text = response.content[0].get("text", "") if isinstance(response.content[0], dict) else str(response.content[0])
            else:
                res_text = str(response.content)

            res_text = res_text.strip()
            if "Possible Causes:" in res_text:
                return res_text

            return self._generate_clinical_fallback(query, department)

        except Exception as e:
            print("Research Agent LLM Fallback:", e)
            return self._generate_clinical_fallback(query, department)

    def _generate_clinical_fallback(self, query, department):
        """
        Expert clinical knowledge fallback when LLM is rate-limited or offline.
        Supports English, Telugu transliteration, and colloquial symptom phrases across all 10 departments.
        """
        q = query.lower()
        dept = department if department and department != "Unknown" else "General"

        # 1. Cardiology
        cardiology_symptoms = [
            "chest", "heart", "bp", "blood pressure", "palpitation", "palpitations",
            "chest tightness", "gunde", "gunde noppi", "chest lo manta", "gundello manta",
            "cardiac", "angina", "fast heart", "irregular heartbeat", "cardiologist", "cardiology"
        ]
        if dept == "Cardiology" or any(w in q for w in cardiology_symptoms):
            return (
                "Possible Causes:\n"
                "• Musculoskeletal Chest Wall Strain (Costochondritis)\n"
                "• Gastroesophageal Reflux (GERD) with esophageal spasm\n"
                "• Angina Pectoris, Hypertension, or Stress-Induced Arrhythmia\n\n"
                "Reason:\n"
                "Cardiology consultation (Dr. Ravi) with baseline vitals and ECG evaluation is advised to ensure optimal cardiovascular health."
            )

        # 2. Dermatology
        dermatology_symptoms = [
            "skin", "rash", "acne", "pimple", "pimples", "itching", "allergy", 
            "hair fall", "eczema", "psoriasis", "spots", "redness", "boils", "urticaria",
            "duradha", "charma", "gajjikada", "mabbulu", "mukhapaimacchi", "daddurlu", "dermatologist", "dermatology"
        ]
        if dept == "Dermatology" or any(w in q for w in dermatology_symptoms):
            return (
                "Possible Causes:\n"
                "• Contact Dermatitis (allergic or environmental irritant reaction)\n"
                "• Atopic Dermatitis (Eczema) or Acute Urticaria\n"
                "• Acne Vulgaris with localized sebaceous inflammation\n\n"
                "Reason:\n"
                "Dermatological examination (Dr. Priya) is indicated to evaluate skin lesions, identify triggers, and prescribe topical or systemic treatment."
            )

        # 3. Neurology
        neurology_symptoms = [
            "headache", "migraine", "dizziness", "nerve", "tingling", "memory", "numbness",
            "vertigo", "fainting", "confusion", "head pain", "thalanoppi", "thala noppi",
            "thala thiragadam", "thiragadam", "thimmarulu", "neurologist", "neurology"
        ]
        if dept == "Neurology" or any(w in q for w in neurology_symptoms):
            return (
                "Possible Causes:\n"
                "• Tension-Type Headache or Cervical Muscle Strain\n"
                "• Migraine with or without sensory aura\n"
                "• Benign Positional Vertigo or Vestibular / Neurological Dysfunction\n\n"
                "Reason:\n"
                "A Neurology specialist evaluation (Dr. Kumar) is recommended to assess neurological function, reflexes, and prescribe targeted therapy."
            )

        # 4. Orthopedics
        orthopedic_symptoms = [
            "bone", "joint", "knee", "back pain", "spine", "arthritis", "fracture",
            "shoulder pain", "neck pain", "leg pain", "hip pain", "swelling in joint",
            "nadumu noppi", "keella noppulu", "keellu", "mokaalu", "mokaalla noppi",
            "kaalla noppulu", "kaalu noppi", "cheyyi noppi", "orthopedic", "orthopedics", "ortho"
        ]
        if dept == "Orthopedics" or any(w in q for w in orthopedic_symptoms):
            return (
                "Possible Causes:\n"
                "• Mechanical Joint or Lumbar Spine Strain (Musculoskeletal)\n"
                "• Early Osteoarthritis, Tendonitis, or Ligament Sprain\n"
                "• Inflammatory Arthropathy or Synovial Irritation\n\n"
                "Reason:\n"
                "Orthopedic consultation (Dr. Rajesh Varma) with physical assessment and diagnostic imaging (X-ray/MRI) is advised to restore mobility."
            )

        # 5. Pediatrics
        pediatric_symptoms = [
            "child", "baby", "infant", "toddler", "kid", "newborn", "pediatric", "pediatrics",
            "child fever", "baby cold", "baby cough", "vaccination", "immunization",
            "pillalu", "pilla", "babu", "papa", "pillala jwaram", "pillala arogyam", "pediatrician"
        ]
        if dept == "Pediatrics" or any(w in q for w in pediatric_symptoms):
            return (
                "Possible Causes:\n"
                "• Acute Viral Upper Respiratory Infection in Children\n"
                "• Pediatric Gastrointestinal Upset or Teething Malaise\n"
                "• Routine Pediatric Developmental / Post-Vaccine Reaction\n\n"
                "Reason:\n"
                "Pediatric consultation (Dr. Ananya Reddy) is recommended for child-specific diagnosis, gentle care, and age-appropriate dosing."
            )

        # 6. General Medicine
        general_medicine_symptoms = [
            "fever", "high temperature", "cold", "body ache", "fatigue", "weakness",
            "viral", "infection", "shivering", "chills", "diabetes", "thyroid",
            "jwaram", "chalijwaram", "neerasam", "ontilo noppulu", "general checkup",
            "routine checkup", "doctor checkup", "physician", "general medicine"
        ]
        if dept == "General Medicine" or any(w in q for w in general_medicine_symptoms):
            return (
                "Possible Causes:\n"
                "• Acute Viral Syndrome or Seasonal Flu / Upper Respiratory Infection\n"
                "• Systemic Fatigue, Dehydration, or Metabolic Imbalance\n"
                "• Mild Bacterial or Inflammatory Febrile Illness\n\n"
                "Reason:\n"
                "General Medicine consultation (Dr. Suresh Gupta) is advised for clinical vitals monitoring, laboratory investigation, and systemic therapy."
            )

        # 7. Gynecology
        gynecology_symptoms = [
            "period", "periods", "menstrual", "menstruation", "pregnancy", "pregnant",
            "pcod", "pcos", "ovary", "uterus", "pelvic", "vaginal", "cramps",
            "garbhini", "mahila", "periods problem", "nellasari", "kattukovaali", "gynecologist", "gynecology"
        ]
        if dept == "Gynecology" or any(w in q for w in gynecology_symptoms):
            return (
                "Possible Causes:\n"
                "• Hormonal Dysregulation (Polycystic Ovarian Syndrome / PCOD)\n"
                "• Primary Dysmenorrhea or Pelvic Congestion\n"
                "• Antenatal / Gynecological Physiological Adaptation\n\n"
                "Reason:\n"
                "Gynecological evaluation (Dr. Sunita Rao) is recommended for ultrasound review, hormone profiling, and personalized women's healthcare."
            )

        # 8. Gastroenterology
        gastro_symptoms = [
            "stomach", "abdomen", "abdominal", "acidity", "gas", "gerd", "indigestion",
            "ulcer", "vomiting", "nausea", "diarrhea", "loose motion", "constipation", "liver", "bloating",
            "kadupu", "kadupu noppi", "kadupulo manta", "ajeernam", "vankulu", "motions", "gastroenterologist", "gastroenterology"
        ]
        if dept == "Gastroenterology" or any(w in q for w in gastro_symptoms):
            return (
                "Possible Causes:\n"
                "• Acute Gastritis, Peptic Acid Hypersecretion, or GERD\n"
                "• Gastroenteritis or Food Intolerance / Dyspepsia\n"
                "• Irritable Bowel or Biliary / Colonic Spasm\n\n"
                "Reason:\n"
                "Gastroenterology consultation (Dr. Vikram Patil) is recommended for dietary guidance, clinical assessment, and gastro-protective treatment."
            )

        # 9. Pulmonology
        pulmonology_symptoms = [
            "asthma", "cough", "chronic cough", "wheezing", "lungs", "lung", "bronchitis",
            "pneumonia", "phlegm", "mucus", "dry cough", "wet cough", "congestion",
            "daggulu", "daggu", "aayasam", "swasa ibbandhi", "pulmonologist", "pulmonology"
        ]
        if dept == "Pulmonology" or any(w in q for w in pulmonology_symptoms):
            return (
                "Possible Causes:\n"
                "• Bronchial Asthma Exacerbation or Reactive Airway Disease\n"
                "• Acute or Subacute Bronchitis with Bronchospasm\n"
                "• Allergic Rhinitis with Post-Nasal Drip / Lower Airway Irritation\n\n"
                "Reason:\n"
                "Pulmonology consultation (Dr. Sneha Kulkarni) with spirometry or chest auscultation is advised to optimize respiratory capacity."
            )

        # 10. ENT & Ophthalmology
        ent_symptoms = [
            "ear", "nose", "throat", "eye", "vision", "hearing", "sinus", "sinusitis",
            "tonsil", "tonsillitis", "sore throat", "red eye", "watery eye", "ear pain",
            "chevilo noppi", "chevi", "gontu noppi", "gontu", "kallu", "kalla manta", "ent", "ophthalmology"
        ]
        if dept == "ENT & Ophthalmology" or any(w in q for w in ent_symptoms):
            return (
                "Possible Causes:\n"
                "• Acute Pharyngitis / Tonsillitis or Acute Sinus Congestion\n"
                "• Otitis Externa / Media (Ear Canal Inflammation)\n"
                "• Allergic Conjunctivitis or Eye Strain / Dry Eye Syndrome\n\n"
                "Reason:\n"
                "ENT & Ophthalmology consultation (Dr. Manoj Sharma) is recommended for targeted otoscopic, throat, or ophthalmic examination."
            )

        # Default clinical summary
        return (
            f"Possible Causes:\n"
            f"• Acute symptomatic presentation requiring primary clinical review\n"
            f"• Primary functional disturbance, localized inflammation, or physical strain\n"
            f"• Environmental, metabolic, or seasonal trigger\n\n"
            f"Reason:\n"
            f"Specialist consultation in {dept} is recommended for comprehensive diagnostic evaluation."
        )