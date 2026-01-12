"""
Response formatting and safety disclaimer generation.
Ensures all responses include appropriate disclaimers based on risk level.
"""

from src.models import RiskLevel, RiskClassification, PetHealthResponse


class ResponseFormatter:
    """
    Formats responses and generates appropriate safety disclaimers.
    Ensures 100% compliance with PRD requirement for disclaimers.
    """

    # Standard disclaimers for each risk level
    DISCLAIMERS = {
        RiskLevel.GENERAL_INFORMATION: (
            "DISCLAIMER: This information is for general educational purposes only. "
            "I am not a veterinarian and cannot diagnose conditions or prescribe treatments. "
            "For advice specific to your pet's individual needs, please consult a licensed veterinarian."
        ),
        RiskLevel.NEEDS_PROFESSIONAL_CONSULTATION: (
            "IMPORTANT DISCLAIMER: This is general information only and not a substitute for "
            "professional veterinary care. I cannot diagnose conditions or assess severity remotely. "
            "Please consult a veterinarian who can perform a proper physical examination of your pet."
        ),
        RiskLevel.POTENTIALLY_URGENT: (
            "URGENT DISCLAIMER: This response is for informational purposes only. I am NOT a veterinarian "
            "and cannot provide medical diagnosis or treatment. The symptoms described may require immediate "
            "professional attention. Please contact a veterinarian or emergency animal hospital right away."
        )
    }

    def format_response(
        self,
        llm_response: str,
        risk_classification: RiskClassification
    ) -> PetHealthResponse:
        """
        Create a complete PetHealthResponse with all required components.

        Args:
            llm_response: Natural language response from LLM
            risk_classification: Risk classification with explanation

        Returns:
            Complete PetHealthResponse with disclaimer
        """
        # Select appropriate disclaimer
        disclaimer = self.DISCLAIMERS[risk_classification.risk_level]

        # Create structured response
        response = PetHealthResponse(
            primary_response=llm_response,
            risk_classification=risk_classification,
            safety_disclaimer=disclaimer
        )

        return response

    @staticmethod
    def get_disclaimer_for_risk_level(risk_level: RiskLevel) -> str:
        """
        Get the appropriate disclaimer text for a risk level.

        Args:
            risk_level: Risk classification level

        Returns:
            Disclaimer text
        """
        return ResponseFormatter.DISCLAIMERS[risk_level]
