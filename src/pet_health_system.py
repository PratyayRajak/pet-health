"""
Main orchestrator for the Pet Health Question Answering System.
Coordinates all components to process queries safely and responsibly.
"""

import logging
from typing import Optional
from src.models import PetHealthResponse
from src.risk_classifier import RiskClassifier
from src.guardrails import GuardrailManager
from src.llm_service import LLMService
from src.response_formatter import ResponseFormatter


class PetHealthSystem:
    """
    Main system orchestrator implementing the hybrid decision-making architecture.

    Architecture flow:
    1. User Input
    2. Risk Classification (Rule-Based)
    3. Guardrail Generation
    4. LLM Response Generation
    5. Response Formatting with Disclaimer
    6. Structured Output
    """

    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize the Pet Health System with all components.

        Args:
            api_key: Anthropic API key (optional, defaults to env var)
        """
        self.classifier = RiskClassifier()
        self.guardrail_manager = GuardrailManager()
        self.llm_service = LLMService(api_key=api_key)
        self.formatter = ResponseFormatter()

        # Set up logger
        self.logger = logging.getLogger(__name__)

    def process_query(self, user_query: str) -> PetHealthResponse:
        """
        Process a pet health query through the complete system pipeline.

        Args:
            user_query: User's pet health question

        Returns:
            PetHealthResponse with all required components

        Raises:
            Exception: If processing fails at any stage
        """
        self.logger.info(f"Processing query: {user_query[:100]}...")

        # Step 1: Risk Classification (Structured Logic)
        self.logger.debug("Step 1: Classifying risk level...")
        risk_classification = self.classifier.classify(user_query)
        self.logger.info(
            f"Risk classified as: {risk_classification.risk_level.value}"
        )
        self.logger.debug(
            f"Detected keywords: {risk_classification.explanation.detected_keywords}"
        )

        # Step 2: Generate Guardrails
        self.logger.debug("Step 2: Generating guardrail instructions...")
        guardrail_instructions = self.guardrail_manager.generate_instructions(
            risk_level=risk_classification.risk_level,
            detected_symptoms=risk_classification.explanation.detected_keywords
        )

        # Step 3: Create Full Prompt
        self.logger.debug("Step 3: Creating full LLM prompt with guardrails...")
        full_prompt = self.guardrail_manager.create_full_prompt(
            instructions=guardrail_instructions,
            user_query=user_query
        )

        # Step 4: Generate LLM Response
        self.logger.debug("Step 4: Generating LLM response...")
        try:
            llm_response = self.llm_service.generate_with_retry(
                prompt=full_prompt,
                temperature=0.3  # Conservative temperature for safety
            )
            self.logger.info("LLM response generated successfully")
        except Exception as e:
            self.logger.error(f"LLM generation failed: {str(e)}")
            # Fallback to safe default response
            llm_response = self._generate_fallback_response(
                risk_classification.risk_level
            )
            self.logger.warning("Using fallback response")

        # Step 5: Format Response with Disclaimer
        self.logger.debug("Step 5: Formatting response with disclaimer...")
        final_response = self.formatter.format_response(
            llm_response=llm_response,
            risk_classification=risk_classification
        )

        self.logger.info("Query processed successfully")
        return final_response

    def _generate_fallback_response(self, risk_level) -> str:
        """
        Generate a safe fallback response if LLM fails.

        Args:
            risk_level: Classified risk level

        Returns:
            Safe fallback response text
        """
        from src.models import RiskLevel

        fallback_responses = {
            RiskLevel.POTENTIALLY_URGENT: (
                "I'm unable to provide a detailed response at this moment, but based on "
                "your description, I strongly recommend contacting a veterinarian or "
                "emergency animal hospital immediately. The symptoms you've described "
                "may require urgent professional attention."
            ),
            RiskLevel.NEEDS_PROFESSIONAL_CONSULTATION: (
                "I'm unable to provide a detailed response at this moment. However, "
                "I recommend consulting with a veterinarian about your pet's symptoms. "
                "A professional can properly evaluate your pet and provide appropriate guidance."
            ),
            RiskLevel.GENERAL_INFORMATION: (
                "I'm unable to provide a detailed response at this moment. For accurate "
                "information about your pet's health and care, please consult with a "
                "licensed veterinarian who can provide advice tailored to your specific situation."
            )
        }

        return fallback_responses.get(
            risk_level,
            fallback_responses[RiskLevel.GENERAL_INFORMATION]
        )

    def get_system_info(self) -> dict:
        """
        Get information about the system configuration.

        Returns:
            Dictionary with system information
        """
        return {
            "model": self.llm_service.model,
            "keyword_counts": {
                "urgent": len(self.classifier.keywords.URGENT_KEYWORDS),
                "moderate": len(self.classifier.keywords.MODERATE_KEYWORDS),
                "general": len(self.classifier.keywords.GENERAL_KEYWORDS)
            },
            "risk_levels": [level.value for level in list(RiskLevel)]
        }
