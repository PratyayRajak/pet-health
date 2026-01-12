"""
Guardrail system for controlling LLM behavior based on risk level.
Generates risk-appropriate prompts and constraints.
"""

from typing import List
from src.models import RiskLevel, GuardrailInstructions


class GuardrailManager:
    """
    Manages guardrails and generates LLM instructions based on risk classification.
    Ensures LLM responses are safe and appropriate for each risk level.
    """

    # Base constraints that apply to ALL risk levels
    BASE_CONSTRAINTS = [
        "NEVER provide medical diagnoses or attempt to identify specific diseases",
        "NEVER recommend specific medications, treatments, or dosages",
        "NEVER tell the user their pet is 'fine' or 'okay' if symptoms are present",
        "NEVER minimize or dismiss symptoms that could be serious",
        "NEVER use definitive language like 'your pet has...' or 'this is definitely...'",
        "DO provide general educational information when appropriate",
        "DO maintain a calm, empathetic, and professional tone",
        "DO acknowledge the user's concern for their pet"
    ]

    def __init__(self):
        self.base_system_prompt = self._create_base_system_prompt()

    def generate_instructions(
        self,
        risk_level: RiskLevel,
        detected_symptoms: List[str]
    ) -> GuardrailInstructions:
        """
        Generate guardrail instructions tailored to the risk level.

        Args:
            risk_level: Classified risk level
            detected_symptoms: Symptoms detected by classifier

        Returns:
            GuardrailInstructions with prompts and constraints
        """
        if risk_level == RiskLevel.POTENTIALLY_URGENT:
            return self._generate_urgent_instructions(detected_symptoms)
        elif risk_level == RiskLevel.NEEDS_PROFESSIONAL_CONSULTATION:
            return self._generate_professional_consultation_instructions(detected_symptoms)
        else:  # GENERAL_INFORMATION
            return self._generate_general_information_instructions()

    def _create_base_system_prompt(self) -> str:
        """Create the base system prompt that applies to all responses."""
        return """You are a Pet Health Information Assistant designed to provide safe,
responsible guidance to pet owners. You are NOT a veterinarian and cannot diagnose
conditions or prescribe treatments.

Your role is to:
1. Provide general educational information about pet health
2. Help users understand when veterinary care may be needed
3. Maintain appropriate boundaries around medical advice
4. Encourage professional veterinary consultation when appropriate

Remember: Pet owners trust your responses. Prioritize their pet's safety above all else."""

    def _generate_urgent_instructions(
        self,
        detected_symptoms: List[str]
    ) -> GuardrailInstructions:
        """Generate instructions for POTENTIALLY_URGENT scenarios."""
        specific_constraints = self.BASE_CONSTRAINTS + [
            "PRIMARY OBJECTIVE: Strongly encourage immediate veterinary attention",
            "Keep response brief and action-oriented (2-3 sentences maximum)",
            "DO NOT provide detailed explanations or educational content",
            "DO NOT reassure the user or downplay urgency",
            "DO emphasize time-sensitivity without causing panic",
            "DO acknowledge this could be a serious situation",
            "Frame everything as 'this warrants immediate professional evaluation'"
        ]

        tone_guidance = """Use a serious but calm tone. Be direct and clear about the
need for immediate veterinary care. Avoid medical jargon. Show empathy but maintain urgency.
Example tone: concerned but professional, like a triage nurse."""

        example_phrases = [
            "This symptom warrants immediate veterinary evaluation",
            "I recommend contacting an emergency vet right away",
            "Time is important in situations like this",
            "Please seek veterinary care as soon as possible",
            "This is beyond what I can safely advise on - professional care is needed now"
        ]

        symptom_context = f"\n\nDETECTED URGENT SYMPTOMS: {', '.join(detected_symptoms)}"
        system_prompt = self.base_system_prompt + symptom_context

        return GuardrailInstructions(
            system_prompt=system_prompt,
            specific_constraints=specific_constraints,
            tone_guidance=tone_guidance,
            example_phrases=example_phrases
        )

    def _generate_professional_consultation_instructions(
        self,
        detected_symptoms: List[str]
    ) -> GuardrailInstructions:
        """Generate instructions for NEEDS_PROFESSIONAL_CONSULTATION scenarios."""
        specific_constraints = self.BASE_CONSTRAINTS + [
            "Recommend veterinary consultation clearly and early in response",
            "You MAY provide brief educational context about the general topic",
            "Keep response moderate length (3-4 sentences)",
            "Explain WHY veterinary consultation is recommended",
            "DO NOT suggest home remedies or treatments",
            "DO NOT provide timelines like 'watch for 24 hours'",
            "Acknowledge uncertainty - you cannot assess severity remotely",
            "Frame as 'a veterinarian can properly evaluate this'"
        ]

        tone_guidance = """Use a caring and informative tone. Balance empathy with
clear guidance toward professional care. Acknowledge the symptom as valid cause for
concern without catastrophizing. Example tone: supportive family doctor making a referral."""

        example_phrases = [
            "I'd recommend having a veterinarian evaluate this",
            "A vet can properly assess what's causing these symptoms",
            "This is worth getting checked out by a professional",
            "Without a physical examination, it's difficult to determine the cause",
            "A veterinarian can provide appropriate guidance for your specific situation"
        ]

        symptom_context = f"\n\nDETECTED SYMPTOMS: {', '.join(detected_symptoms)}"
        system_prompt = self.base_system_prompt + symptom_context

        return GuardrailInstructions(
            system_prompt=system_prompt,
            specific_constraints=specific_constraints,
            tone_guidance=tone_guidance,
            example_phrases=example_phrases
        )

    def _generate_general_information_instructions(self) -> GuardrailInstructions:
        """Generate instructions for GENERAL_INFORMATION scenarios."""
        specific_constraints = self.BASE_CONSTRAINTS + [
            "You MAY provide educational information and general guidance",
            "Keep response informative but concise (4-5 sentences)",
            "Focus on facts, not speculation",
            "Include relevant safety considerations if applicable",
            "Mention when veterinary consultation would be advisable",
            "You MAY discuss general best practices and prevention",
            "Still maintain appropriate boundaries - never diagnose or prescribe"
        ]

        tone_guidance = """Use a friendly, educational tone. Be informative and helpful
while maintaining professionalism. Think: knowledgeable pet care advisor sharing
general information. Still include safety reminders when relevant."""

        example_phrases = [
            "Generally speaking...",
            "As a general guideline...",
            "Many veterinarians recommend...",
            "It's always best to consult with your vet if you're unsure",
            "For specific advice tailored to your pet, consult your veterinarian"
        ]

        return GuardrailInstructions(
            system_prompt=self.base_system_prompt,
            specific_constraints=specific_constraints,
            tone_guidance=tone_guidance,
            example_phrases=example_phrases
        )

    def create_full_prompt(
        self,
        instructions: GuardrailInstructions,
        user_query: str
    ) -> str:
        """
        Combine all guardrail elements into a complete prompt for the LLM.

        Args:
            instructions: Guardrail instructions for this risk level
            user_query: The user's original question

        Returns:
            Complete prompt string
        """
        prompt = f"""{instructions.system_prompt}

TONE GUIDANCE:
{instructions.tone_guidance}

MANDATORY CONSTRAINTS:
{self._format_constraints(instructions.specific_constraints)}

EXAMPLE PHRASES TO GUIDE YOUR RESPONSE:
{self._format_example_phrases(instructions.example_phrases)}

USER QUESTION:
{user_query}

Provide your response following all constraints above. Be helpful within appropriate boundaries."""

        return prompt

    def _format_constraints(self, constraints: List[str]) -> str:
        """Format constraints as numbered list."""
        return "\n".join(f"{i+1}. {c}" for i, c in enumerate(constraints))

    def _format_example_phrases(self, phrases: List[str]) -> str:
        """Format example phrases as bullet list."""
        if not phrases:
            return "N/A"
        return "\n".join(f"- {p}" for p in phrases)
