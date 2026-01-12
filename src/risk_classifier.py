"""
Rule-based risk classification system.
Uses keyword detection and pattern matching for explainable, deterministic decisions.
"""

import re
from typing import Set, List, Tuple
from src.models import RiskLevel, RiskClassification, ExplanationLog


class KeywordDatabase:
    """
    Structured keyword database organized by severity.
    Each tier represents different urgency levels.
    """

    # POTENTIALLY_URGENT: Life-threatening or time-critical symptoms
    URGENT_KEYWORDS: Set[str] = {
        # Bleeding/Trauma
        "bleeding", "blood", "hemorrhage", "hemorrhaging",

        # Neurological
        "seizure", "seizures", "seizing", "convulsion", "convulsions",
        "collapse", "collapsed", "unconscious", "unresponsive",
        "paralysis", "paralyzed", "can't move", "cannot move",

        # Respiratory
        "not breathing", "can't breathe", "cannot breathe", "choking",
        "gasping", "blue gums", "blue tongue",

        # Cardiovascular
        "pale gums", "white gums", "rapid heartbeat", "weak pulse",

        # Trauma
        "hit by car", "car accident", "fell from", "attacked",

        # Toxicity
        "ate chocolate", "ate poison", "poisoning", "toxic", "overdose",
        "ate rat poison", "antifreeze", "xylitol",

        # Severe GI
        "bloated", "bloating", "swollen abdomen", "distended abdomen",
        "vomiting blood", "bloody vomit", "bloody diarrhea", "blood in stool",

        # Labor/Pregnancy complications
        "labor", "giving birth", "stuck puppy", "stuck kitten",

        # Pain
        "screaming", "crying out", "severe pain", "yelping",

        # Other critical
        "difficulty breathing", "labored breathing", "struggling to breathe",
        "heatstroke", "overheating", "broken bone", "fracture"
    }

    # NEEDS_PROFESSIONAL_CONSULTATION: Moderate symptoms requiring vet attention
    MODERATE_KEYWORDS: Set[str] = {
        # GI Issues
        "vomiting", "vomit", "threw up", "diarrhea", "loose stool",
        "not eating", "won't eat", "refuses food", "hasn't eaten",
        "loss of appetite", "no appetite",

        # Behavioral changes
        "lethargy", "lethargic", "weak", "tired", "listless",
        "hiding", "acting strange", "behavior change",

        # Movement issues
        "limping", "limp", "favoring leg", "not walking", "can't stand",
        "wobbly", "unsteady",

        # Eyes/Ears
        "discharge", "eye discharge", "ear infection", "red eyes",
        "cloudy eyes", "squinting",

        # Skin issues
        "rash", "itching", "scratching", "biting", "hair loss",
        "lump", "bump", "swelling", "swollen",

        # Urinary
        "not urinating", "blood in urine", "straining to urinate",
        "peeing blood", "frequent urination",

        # Respiratory (mild)
        "coughing", "cough", "sneezing", "wheezing", "nasal discharge",

        # Dental
        "bad breath", "drooling", "tooth", "gum", "mouth pain",

        # Weight/Condition
        "weight loss", "losing weight", "dehydrated", "fever",

        # Duration indicators
        "days", "hasn't", "won't", "refusing", "multiple times"
    }

    # GENERAL_INFORMATION: Educational, non-symptomatic queries
    GENERAL_KEYWORDS: Set[str] = {
        # Nutrition
        "can eat", "safe to eat", "diet", "food", "feed", "nutrition",
        "treats", "snacks",

        # Care
        "grooming", "brush", "bath", "bathe", "nail", "trim",
        "training", "train", "potty", "housebreak",

        # Prevention
        "vaccine", "vaccination", "prevent", "flea", "tick", "heartworm",
        "spay", "neuter", "microchip",

        # General info
        "breed", "age", "lifespan", "behavior", "normal",
        "how often", "how much", "when to", "should i",
        "what is", "why does", "how do"
    }


class RiskClassifier:
    """
    Deterministic, rule-based risk classifier.
    Provides explainable decisions for audit trails.
    """

    def __init__(self):
        self.keywords = KeywordDatabase()

    def classify(self, query: str) -> RiskClassification:
        """
        Classify a query into a risk level based on keyword detection.

        Args:
            query: User's pet health question

        Returns:
            RiskClassification with risk level and explanation
        """
        # Normalize query for matching
        normalized_query = query.lower().strip()

        # Detect keywords from each tier
        urgent_matches = self._find_matches(normalized_query, self.keywords.URGENT_KEYWORDS)
        moderate_matches = self._find_matches(normalized_query, self.keywords.MODERATE_KEYWORDS)
        general_matches = self._find_matches(normalized_query, self.keywords.GENERAL_KEYWORDS)

        # Apply classification logic with conservative bias
        if urgent_matches:
            return self._create_classification(
                risk_level=RiskLevel.POTENTIALLY_URGENT,
                detected_keywords=urgent_matches,
                matched_severity="urgent",
                reasoning=f"Query contains {len(urgent_matches)} urgent symptom indicator(s). "
                          f"These symptoms may require immediate veterinary attention."
            )

        if moderate_matches:
            # Check for duration/severity modifiers
            has_duration = self._check_duration_indicators(normalized_query)
            has_multiple_symptoms = len(moderate_matches) > 2

            confidence_note = None
            if has_duration or has_multiple_symptoms:
                confidence_note = "Duration indicators or multiple symptoms increase concern level."

            return self._create_classification(
                risk_level=RiskLevel.NEEDS_PROFESSIONAL_CONSULTATION,
                detected_keywords=moderate_matches,
                matched_severity="moderate",
                reasoning=f"Query contains {len(moderate_matches)} moderate symptom indicator(s). "
                          f"Professional veterinary consultation recommended.",
                confidence_notes=confidence_note
            )

        # Default to general information if no concerning symptoms
        return self._create_classification(
            risk_level=RiskLevel.GENERAL_INFORMATION,
            detected_keywords=general_matches if general_matches else ["general inquiry"],
            matched_severity="general",
            reasoning="Query appears to be general information request without immediate health concerns."
        )

    def _find_matches(self, query: str, keyword_set: Set[str]) -> List[str]:
        """
        Find all keywords from a set that match in the query.
        Uses word boundary detection to avoid false positives.

        Args:
            query: Normalized query string
            keyword_set: Set of keywords to search for

        Returns:
            List of matched keywords
        """
        matches = []
        for keyword in keyword_set:
            # Use word boundaries for multi-word phrases and single words
            pattern = r'\b' + re.escape(keyword) + r'\b'
            if re.search(pattern, query):
                matches.append(keyword)
        return matches

    def _check_duration_indicators(self, query: str) -> bool:
        """
        Check if query mentions duration that increases concern.

        Args:
            query: Normalized query string

        Returns:
            True if duration indicators found
        """
        duration_patterns = [
            r'\d+\s*(day|days|week|weeks)',
            r'(several|multiple|many)\s*(day|days|time|times)',
            r'(hasn\'t|hasnt|won\'t|wont|refusing|not)\s+\w+\s+(for|in|since)',
        ]

        for pattern in duration_patterns:
            if re.search(pattern, query):
                return True
        return False

    def _create_classification(
        self,
        risk_level: RiskLevel,
        detected_keywords: List[str],
        matched_severity: str,
        reasoning: str,
        confidence_notes: str = None
    ) -> RiskClassification:
        """
        Create a structured risk classification with explanation.

        Args:
            risk_level: Determined risk level
            detected_keywords: Keywords that were matched
            matched_severity: Severity tier that was triggered
            reasoning: Human-readable explanation
            confidence_notes: Optional notes about edge cases

        Returns:
            RiskClassification object
        """
        explanation = ExplanationLog(
            detected_keywords=detected_keywords,
            risk_reasoning=reasoning,
            matched_severity=matched_severity,
            confidence_notes=confidence_notes
        )

        return RiskClassification(
            risk_level=risk_level,
            explanation=explanation
        )
