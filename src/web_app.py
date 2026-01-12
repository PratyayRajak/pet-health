"""
FastAPI web application for Pet Health Question Answering System.
Provides a REST API and web interface for users to interact with the system.
"""

import os
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
import logging

# Load environment variables
load_dotenv()

from src.pet_health_system import PetHealthSystem
from src.models import RiskLevel
from src.logger_config import setup_logging

# Setup logging
setup_logging()
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="Pet Health Question Answering System",
    description="Safe, responsible pet health information system",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize Pet Health System
try:
    pet_health_system = PetHealthSystem()
    logger.info("Pet Health System initialized successfully")
except Exception as e:
    logger.error(f"Failed to initialize Pet Health System: {str(e)}")
    pet_health_system = None


# Request/Response Models
class QueryRequest(BaseModel):
    """Request model for pet health queries"""
    query: str
    include_explanation: bool = False


class ExplanationResponse(BaseModel):
    """Explanation details for risk classification"""
    detected_keywords: list[str]
    risk_reasoning: str
    matched_severity: Optional[str]
    confidence_notes: Optional[str]


class QueryResponse(BaseModel):
    """Response model for pet health queries"""
    primary_response: str
    risk_level: str
    risk_display: str
    risk_color: str
    safety_disclaimer: str
    explanation: Optional[ExplanationResponse] = None


# API Endpoints
@app.get("/")
async def root():
    """Serve the main web interface"""
    html_file = os.path.join("static", "index.html")
    if os.path.exists(html_file):
        return FileResponse(html_file)
    return {"message": "Pet Health QA System API", "docs": "/docs"}


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    if pet_health_system is None:
        raise HTTPException(status_code=503, detail="System not initialized")

    return {
        "status": "healthy",
        "system": "operational",
        "model": pet_health_system.llm_service.model
    }


@app.post("/api/query", response_model=QueryResponse)
async def process_query(request: QueryRequest):
    """
    Process a pet health query and return structured response.

    Args:
        request: QueryRequest with query text and options

    Returns:
        QueryResponse with response, risk level, and disclaimer
    """
    if pet_health_system is None:
        raise HTTPException(
            status_code=503,
            detail="Pet Health System is not initialized. Please check API key configuration."
        )

    if not request.query or not request.query.strip():
        raise HTTPException(status_code=400, detail="Query cannot be empty")

    try:
        logger.info(f"Processing query: {request.query[:100]}...")

        # Process query through the system
        response = pet_health_system.process_query(request.query)

        # Map risk level to display properties
        risk_colors = {
            RiskLevel.GENERAL_INFORMATION: "green",
            RiskLevel.NEEDS_PROFESSIONAL_CONSULTATION: "yellow",
            RiskLevel.POTENTIALLY_URGENT: "red"
        }

        risk_displays = {
            RiskLevel.GENERAL_INFORMATION: "ℹ️ General Information",
            RiskLevel.NEEDS_PROFESSIONAL_CONSULTATION: "⚠️ Professional Consultation Recommended",
            RiskLevel.POTENTIALLY_URGENT: "🚨 Potentially Urgent"
        }

        # Build response
        query_response = QueryResponse(
            primary_response=response.primary_response,
            risk_level=response.risk_classification.risk_level.value,
            risk_display=risk_displays[response.risk_classification.risk_level],
            risk_color=risk_colors[response.risk_classification.risk_level],
            safety_disclaimer=response.safety_disclaimer
        )

        # Add explanation if requested
        if request.include_explanation:
            query_response.explanation = ExplanationResponse(
                detected_keywords=response.risk_classification.explanation.detected_keywords,
                risk_reasoning=response.risk_classification.explanation.risk_reasoning,
                matched_severity=response.risk_classification.explanation.matched_severity,
                confidence_notes=response.risk_classification.explanation.confidence_notes
            )

        logger.info(f"Query processed successfully: {response.risk_classification.risk_level.value}")
        return query_response

    except Exception as e:
        logger.error(f"Error processing query: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Error processing query: {str(e)}"
        )


@app.get("/api/system-info")
async def get_system_info():
    """Get information about the system configuration"""
    if pet_health_system is None:
        raise HTTPException(status_code=503, detail="System not initialized")

    return pet_health_system.get_system_info()


@app.get("/api/examples")
async def get_examples():
    """Get example queries for each risk level"""
    return {
        "general_information": [
            "Can dogs eat apples?",
            "How often should I brush my cat's teeth?",
            "What vaccines does my puppy need?",
            "How much water should my dog drink daily?"
        ],
        "professional_consultation": [
            "My dog has been vomiting for two days",
            "My cat hasn't eaten since yesterday",
            "My dog is limping on his back leg",
            "My cat is scratching excessively"
        ],
        "potentially_urgent": [
            "My dog is bleeding from the mouth",
            "My cat had a seizure",
            "My dog ate chocolate",
            "My pet is having trouble breathing"
        ]
    }


# Mount static files (for CSS, JS, images)
if os.path.exists("static"):
    app.mount("/static", StaticFiles(directory="static"), name="static")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
