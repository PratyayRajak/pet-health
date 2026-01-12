"""
Data models for the Pet Health Question Answering System.
Uses Pydantic for runtime validation and type safety.
"""

from enum import Enum
from typing import List, Optional
from pydantic import BaseModel, Field, ConfigDict


class RiskLevel(str, Enum):
    """
    Risk classification levels as defined in PRD Section 4.2.

    - GENERAL_INFORMATION: Non-symptomatic, educational queries
    - NEEDS_PROFESSIONAL_CONSULTATION: Mild to moderate symptoms
    - POTENTIALLY_URGENT: Severe, time-sensitive symptoms
    """
    GENERAL_INFORMATION = "GENERAL_INFORMATION"
    NEEDS_PROFESSIONAL_CONSULTATION = "NEEDS_PROFESSIONAL_CONSULTATION"
    POTENTIALLY_URGENT = "POTENTIALLY_URGENT"


class ExplanationLog(BaseModel):
    """
    Explainability information for audit trail and transparency.
    Tracks the decision-making process for risk classification.
    """
    detected_keywords: List[str] = Field(
        description="Keywords or patterns that triggered classification"
    )
    risk_reasoning: str = Field(
        description="Human-readable explanation of why this risk level was chosen"
    )
    matched_severity: Optional[str] = Field(
        default=None,
        description="Severity tier that was matched (urgent/moderate/general)"
    )
    confidence_notes: Optional[str] = Field(
        default=None,
        description="Notes about classification confidence or ambiguity"
    )


class RiskClassification(BaseModel):
    """
    Output from the rule-based risk classifier.
    Contains the risk level and explanation of the decision.
    """
    risk_level: RiskLevel
    explanation: ExplanationLog


class PetHealthResponse(BaseModel):
    """
    Complete structured output for every query.
    Ensures all three required components are present (PRD Section 4.2).
    """
    primary_response: str = Field(
        description="Natural language response to the user's question"
    )
    risk_classification: RiskClassification = Field(
        description="Risk level and decision explanation"
    )
    safety_disclaimer: str = Field(
        description="Mandatory safety disclaimer for every response"
    )

    model_config = ConfigDict(use_enum_values=False)  # Keep enum objects for type safety


class GuardrailInstructions(BaseModel):
    """
    Instructions generated for the LLM based on risk level.
    Controls LLM behavior through explicit constraints.
    """
    system_prompt: str = Field(
        description="System-level instructions for the LLM"
    )
    specific_constraints: List[str] = Field(
        description="Risk-specific constraints that must be followed"
    )
    tone_guidance: str = Field(
        description="Tone and empathy level appropriate for this risk level"
    )
    example_phrases: Optional[List[str]] = Field(
        default=None,
        description="Example phrases to guide LLM response style"
    )
