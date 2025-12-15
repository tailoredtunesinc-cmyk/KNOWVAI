"""
KnowVA Python Execution Layer
FastAPI application for AI agents and webhook handlers
"""

from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, HttpUrl
from typing import Optional, Dict, Any
import logging
from datetime import datetime

from lead_enrichment import LeadEnrichmentAgent
from design_analyzer import DesignAnalyzerAgent
from retell_bridge import RetellBridgeAgent
from database import DatabaseManager

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('/app/logs/agents.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="KnowVA Execution Layer",
    description="Voice AI Agency Intelligence - Execution Layer API",
    version="1.0.0"
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize services
db = DatabaseManager()
lead_enrichment = LeadEnrichmentAgent(db)
design_analyzer = DesignAnalyzerAgent(db)
retell_bridge = RetellBridgeAgent(db)


# Pydantic models
class LeadInput(BaseModel):
    email: str
    company_name: Optional[str] = None
    website_url: Optional[HttpUrl] = None
    phone: Optional[str] = None
    intent: Optional[str] = None


class EnrichmentRequest(BaseModel):
    lead_id: str
    website_url: HttpUrl


class CallRequest(BaseModel):
    lead_id: str
    phone: str
    script: str


class WebhookPayload(BaseModel):
    event: str
    data: Dict[str, Any]


# Health check
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "service": "knowva-execution-layer"
    }


# Lead Management Endpoints
@app.post("/api/leads")
async def create_lead(lead: LeadInput):
    """Create a new lead in the system"""
    try:
        lead_id = await db.create_lead(lead.dict())
        logger.info(f"Created lead: {lead_id}")
        return {"lead_id": lead_id, "status": "created"}
    except Exception as e:
        logger.error(f"Error creating lead: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/leads/{lead_id}")
async def get_lead(lead_id: str):
    """Retrieve lead information"""
    try:
        lead = await db.get_lead(lead_id)
        if not lead:
            raise HTTPException(status_code=404, detail="Lead not found")
        return lead
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving lead: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


# Data Scraper Agent Endpoints
@app.post("/api/enrich/lead")
async def enrich_lead(request: EnrichmentRequest, background_tasks: BackgroundTasks):
    """
    Trigger lead enrichment process
    Runs data scraping and analysis in background
    """
    try:
        background_tasks.add_task(
            lead_enrichment.enrich_lead,
            request.lead_id,
            str(request.website_url)
        )
        return {
            "status": "processing",
            "lead_id": request.lead_id,
            "message": "Lead enrichment started"
        }
    except Exception as e:
        logger.error(f"Error starting enrichment: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/analyze/design")
async def analyze_design(request: EnrichmentRequest, background_tasks: BackgroundTasks):
    """
    Trigger design analysis for a website
    Analyzes colors, typography, layout issues, and pain points
    """
    try:
        background_tasks.add_task(
            design_analyzer.analyze_website,
            request.lead_id,
            str(request.website_url)
        )
        return {
            "status": "processing",
            "lead_id": request.lead_id,
            "message": "Design analysis started"
        }
    except Exception as e:
        logger.error(f"Error starting design analysis: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/analysis/{lead_id}")
async def get_analysis(lead_id: str):
    """Retrieve design analysis results for a lead"""
    try:
        analysis = await db.get_design_analysis(lead_id)
        if not analysis:
            raise HTTPException(status_code=404, detail="Analysis not found")
        return analysis
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving analysis: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


# Retell Bridge Agent Endpoints
@app.post("/api/call/initiate")
async def initiate_call(request: CallRequest):
    """
    Initiate a voice call via Retell AI
    Uses the provided script for the conversation
    """
    try:
        call_id = await retell_bridge.initiate_call(
            request.lead_id,
            request.phone,
            request.script
        )
        return {
            "status": "initiated",
            "call_id": call_id,
            "lead_id": request.lead_id
        }
    except Exception as e:
        logger.error(f"Error initiating call: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/webhook/retell")
async def retell_webhook(payload: WebhookPayload):
    """
    Webhook handler for Retell AI events
    Processes call events and updates database
    """
    try:
        await retell_bridge.handle_webhook(payload.dict())
        return {"status": "processed"}
    except Exception as e:
        logger.error(f"Error processing Retell webhook: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/transcript/{call_id}")
async def get_transcript(call_id: str):
    """Retrieve call transcript and analysis"""
    try:
        transcript = await db.get_transcript(call_id)
        if not transcript:
            raise HTTPException(status_code=404, detail="Transcript not found")
        return transcript
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving transcript: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


# n8n Webhook Endpoints
@app.post("/api/webhook/n8n")
async def n8n_webhook(payload: Dict[str, Any]):
    """
    Generic webhook handler for n8n workflows
    Logs and processes automation triggers
    """
    try:
        await db.log_webhook("n8n", payload, "received")
        logger.info(f"n8n webhook received: {payload.get('event', 'unknown')}")
        return {"status": "received", "timestamp": datetime.utcnow().isoformat()}
    except Exception as e:
        logger.error(f"Error processing n8n webhook: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
