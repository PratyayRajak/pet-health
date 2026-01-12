"""
Pet Health Question Answering System

A safe, responsible system for providing pet health information while
avoiding medical diagnosis or treatment recommendations.
"""

__version__ = "1.0.0"
__author__ = "Pet Health QA Team"

from src.pet_health_system import PetHealthSystem
from src.models import RiskLevel, PetHealthResponse

__all__ = [
    "PetHealthSystem",
    "RiskLevel",
    "PetHealthResponse",
]
