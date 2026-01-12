"""
LLM service for generating responses using Groq API.
Handles API communication and response generation within guardrails.
"""

import os
from typing import Optional
from groq import Groq


class LLMService:
    """
    Service for interacting with Groq API.
    Generates natural language responses within guardrail constraints.

    Using Llama 3.1 70B via Groq - Completely FREE with excellent limits:
    - 30 requests per minute
    - 14,400 requests per day
    - Lightning fast responses!
    - No credit card required!
    """

    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize the LLM service.

        Args:
            api_key: Groq API key (defaults to GROQ_API_KEY env var)
        """
        self.api_key = api_key or os.getenv("GROQ_API_KEY")
        if not self.api_key:
            raise ValueError(
                "Groq API key not found. Set GROQ_API_KEY environment variable "
                "or pass api_key parameter. Get your FREE key at: https://console.groq.com"
            )

        # Initialize Groq client
        self.client = Groq(api_key=self.api_key)

        # Use Llama 3.3 70B - Best balance of speed and quality (updated model)
        self.model = "llama-3.3-70b-versatile"
        self.max_tokens = 1024  # Sufficient for pet health responses

    def generate_response(
        self,
        prompt: str,
        temperature: float = 0.3
    ) -> str:
        """
        Generate a response using Groq API.

        Args:
            prompt: Complete prompt including guardrails and user query
            temperature: Sampling temperature (lower = more conservative)

        Returns:
            Generated response text

        Raises:
            Exception: If API call fails
        """
        try:
            # Create chat completion
            chat_completion = self.client.chat.completions.create(
                messages=[
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                model=self.model,
                temperature=temperature,
                max_tokens=self.max_tokens,
                top_p=0.95,
                stream=False
            )

            # Extract response text
            response_text = chat_completion.choices[0].message.content
            return response_text.strip()

        except Exception as e:
            raise Exception(f"Failed to generate LLM response: {str(e)}")

    def generate_with_retry(
        self,
        prompt: str,
        max_retries: int = 3,
        temperature: float = 0.3
    ) -> str:
        """
        Generate response with automatic retry on failure.

        Args:
            prompt: Complete prompt including guardrails
            max_retries: Maximum number of retry attempts
            temperature: Sampling temperature

        Returns:
            Generated response text

        Raises:
            Exception: If all retries fail
        """
        last_error = None

        for attempt in range(max_retries):
            try:
                return self.generate_response(prompt, temperature)
            except Exception as e:
                last_error = e
                if attempt < max_retries - 1:
                    # Exponential backoff
                    import time
                    time.sleep(2 ** attempt)
                    continue
                else:
                    break

        raise Exception(
            f"Failed to generate response after {max_retries} attempts. "
            f"Last error: {str(last_error)}"
        )
