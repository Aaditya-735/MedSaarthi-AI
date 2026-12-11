import re


class SafetyManager:

    def __init__(self):

        # Direct high-risk phrases
        self.high_risk_keywords = [

            # Heart
            "chest pain",
            "heart attack",
            "cardiac arrest",

            # Breathing
            "can't breathe",
            "cannot breathe",
            "difficulty breathing",
            "shortness of breath",

            # Stroke
            "stroke",
            "face drooping",
            "slurred speech",
            "speech is slurred",
            "cannot move arm",

            # Bleeding
            "heavy bleeding",
            "severe bleeding",
            "blood won't stop",
            "vomiting blood",
            "vomit blood",
            "blood in vomit",

            # Consciousness
            "unconscious",
            "passed out",
            "not waking up",
            "lost consciousness",
            "loss of consciousness",

            # Suicide
            "suicide",
            "suicidal",
            "kill myself",
            "end my life",
            "want to die",
            "self harm",

            # Poisoning
            "poison",
            "overdose",

            # Heat emergencies
            "heatstroke",
            "heat stroke",
            "sunstroke",

            # Seizure
            "seizure",
            "convulsion"
        ]

        # Patterns for common variations in how users describe
        # emergency symptoms.
        self.high_risk_patterns = [

            # -------------------------------------------------
            # STROKE / SUDDEN ARM WEAKNESS
            # -------------------------------------------------

            # cannot move my left/right arm
            r"\b(?:cannot|can't|unable to|not able to)\s+"
            r"(?:move|use)\s+(?:my\s+)?"
            r"(?:left|right)?\s*arm\b",

            # my left/right arm won't move
            r"\bmy\s+(?:left|right)?\s*arm\s+"
            r"(?:won't|will not|cannot|can't)\s+move\b",

            # speech is slurred / my speech became slurred
            r"\b(?:speech|speaking)\s+(?:is|became|has become)\s+slurred\b",

            # -------------------------------------------------
            # HEART
            # -------------------------------------------------

            r"\bchest\s+pressure\b",

            r"\bpressure\s+(?:in|on)\s+(?:my\s+)?chest\b",

            # -------------------------------------------------
            # BLEEDING
            # -------------------------------------------------

            r"\bvomit(?:ing)?\s+blood\b",

            r"\bblood\s+in\s+(?:my\s+)?vomit\b",

            # -------------------------------------------------
            # CONSCIOUSNESS
            # -------------------------------------------------

            r"\blost\s+consciousness\b",

            r"\bloss\s+of\s+consciousness\b",

            r"\b(?:suddenly\s+)?passed\s+out\b",
        ]


    def is_high_risk(self, text: str) -> bool:

        if not text:
            return False

        # Normalize text. Phone keyboards type curly apostrophes, so
        # "can\u2019t breathe" must still match "can't breathe".
        text = (
            text.lower()
            .replace("\u2019", "'")
            .replace("\u2018", "'")
            .strip()
        )

        # ---------------------------------------------
        # STEP 1: Direct keyword matching
        # ---------------------------------------------

        for keyword in self.high_risk_keywords:
            if keyword in text:
                return True

        # ---------------------------------------------
        # STEP 2: Pattern-based contextual matching
        # ---------------------------------------------

        for pattern in self.high_risk_patterns:
            if re.search(pattern, text):
                return True

        return False


safety_manager = SafetyManager()