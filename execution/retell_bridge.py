"""
Retell Bridge Agent
Handles Retell AI voice call integration and transcript logging
"""

import httpx
import logging
from typing import Dict, Any
from datetime import datetime
import os

logger = logging.getLogger(__name__)


class RetellBridgeAgent:
    def __init__(self, db_manager):
        self.db = db_manager
        self.api_key = os.getenv("RETELL_API_KEY")
        self.workspace_id = os.getenv("RETELL_WORKSPACE_ID")
        self.base_url = "https://api.retellai.com"
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "x-retell-workspace-id": self.workspace_id
        }

    async def initiate_call(self, lead_id: str, phone: str, script: str) -> str:
        """
        Initiate an outbound voice call via Retell AI
        Returns the call_id for tracking
        """
        try:
            logger.info(f"Initiating call for lead {lead_id} to {phone}")
            
            payload = {
                "from_number": os.getenv("RETELL_PHONE_NUMBER"),
                "to_number": phone,
                "agent_id": os.getenv("RETELL_AGENT_ID"),
                "metadata": {
                    "lead_id": lead_id,
                    "script": script
                }
            }
            
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    f"{self.base_url}/create-phone-call",
                    json=payload,
                    headers=self.headers
                )
                response.raise_for_status()
                data = response.json()
                
                call_id = data.get("call_id")
                
                # Log call initiation
                await self.db.save_agent_context(
                    lead_id,
                    "call_initiated",
                    {
                        "call_id": call_id,
                        "phone": phone,
                        "initiated_at": datetime.utcnow().isoformat()
                    }
                )
                
                logger.info(f"Call initiated: {call_id}")
                return call_id
                
        except Exception as e:
            logger.error(f"Error initiating call for lead {lead_id}: {str(e)}")
            raise

    async def handle_webhook(self, payload: Dict[str, Any]):
        """
        Handle Retell AI webhook events
        Processes call events and updates database
        """
        try:
            event = payload.get("event")
            call_data = payload.get("data", {})
            call_id = call_data.get("call_id")
            
            logger.info(f"Received Retell webhook: {event} for call {call_id}")
            
            if event == "call_started":
                await self._handle_call_started(call_data)
            elif event == "call_ended":
                await self._handle_call_ended(call_data)
            elif event == "call_analyzed":
                await self._handle_call_analyzed(call_data)
            
            # Log webhook
            await self.db.log_webhook("retell", payload, "processed")
            
        except Exception as e:
            logger.error(f"Error handling Retell webhook: {str(e)}")
            await self.db.log_webhook("retell", payload, f"error: {str(e)}")

    async def _handle_call_started(self, call_data: Dict[str, Any]):
        """Handle call started event"""
        call_id = call_data.get("call_id")
        lead_id = call_data.get("metadata", {}).get("lead_id")
        
        if lead_id:
            await self.db.save_agent_context(
                lead_id,
                "call_started",
                {
                    "call_id": call_id,
                    "started_at": call_data.get("start_timestamp")
                }
            )

    async def _handle_call_ended(self, call_data: Dict[str, Any]):
        """Handle call ended event"""
        call_id = call_data.get("call_id")
        lead_id = call_data.get("metadata", {}).get("lead_id")
        
        if lead_id:
            # Save basic call info
            transcript_data = {
                "call_id": call_id,
                "transcript": call_data.get("transcript", ""),
                "duration_seconds": call_data.get("duration_seconds", 0),
                "call_status": call_data.get("call_status", "completed"),
                "started_at": call_data.get("start_timestamp"),
                "ended_at": call_data.get("end_timestamp"),
                "sentiment": "neutral",
                "objection_level": 0,
                "key_points": {},
                "next_action": "follow_up"
            }
            
            await self.db.save_transcript(lead_id, call_id, transcript_data)

    async def _handle_call_analyzed(self, call_data: Dict[str, Any]):
        """
        Handle call analyzed event with transcript and sentiment
        Updates existing transcript with analysis
        """
        call_id = call_data.get("call_id")
        lead_id = call_data.get("metadata", {}).get("lead_id")
        
        if not lead_id:
            return
        
        # Extract analysis data
        analysis = call_data.get("analysis", {})
        transcript = call_data.get("transcript", "")
        
        # Analyze objection level from transcript
        objection_level = self._analyze_objections(transcript)
        
        # Extract key points
        key_points = {
            "sentiment": analysis.get("sentiment", "neutral"),
            "summary": analysis.get("summary", ""),
            "topics": analysis.get("topics", []),
            "action_items": analysis.get("action_items", [])
        }
        
        # Determine next action
        next_action = self._determine_next_action(objection_level, analysis)
        
        # Update transcript with analysis
        transcript_data = {
            "call_id": call_id,
            "transcript": transcript,
            "sentiment": analysis.get("sentiment", "neutral"),
            "objection_level": objection_level,
            "key_points": key_points,
            "next_action": next_action,
            "duration_seconds": call_data.get("duration_seconds", 0),
            "call_status": "analyzed",
            "started_at": call_data.get("start_timestamp"),
            "ended_at": call_data.get("end_timestamp")
        }
        
        await self.db.save_transcript(lead_id, call_id, transcript_data)
        
        # Update lead score based on call performance
        new_score = self._calculate_post_call_score(objection_level, analysis)
        await self.db.update_lead_score(lead_id, new_score)

    def _analyze_objections(self, transcript: str) -> int:
        """
        Analyze transcript for objection level
        Returns 0-3 (0=no objections, 3=strong objections)
        """
        if not transcript:
            return 0
        
        transcript_lower = transcript.lower()
        
        # Strong objection indicators
        strong_objections = [
            "not interested",
            "too expensive",
            "don't need",
            "already have",
            "not right now"
        ]
        
        # Medium objection indicators
        medium_objections = [
            "need to think",
            "talk to my team",
            "get back to you",
            "maybe later",
            "call me back"
        ]
        
        strong_count = sum(1 for phrase in strong_objections if phrase in transcript_lower)
        medium_count = sum(1 for phrase in medium_objections if phrase in transcript_lower)
        
        if strong_count >= 2:
            return 3
        elif strong_count >= 1:
            return 2
        elif medium_count >= 2:
            return 1
        else:
            return 0

    def _determine_next_action(self, objection_level: int, analysis: Dict[str, Any]) -> str:
        """
        Determine next action based on call analysis
        Follows the 02_sales_playbook.md logic
        """
        sentiment = analysis.get("sentiment", "neutral")
        
        if objection_level == 0 and sentiment in ["positive", "very_positive"]:
            return "send_proposal"
        elif objection_level <= 1:
            return "follow_up_email"
        elif objection_level == 2:
            return "nurture_sequence"
        else:
            return "disqualify"

    def _calculate_post_call_score(self, objection_level: int, analysis: Dict[str, Any]) -> int:
        """Calculate lead score after call"""
        base_score = 60
        sentiment = analysis.get("sentiment", "neutral")
        
        # Sentiment bonus/penalty
        sentiment_scores = {
            "very_positive": 30,
            "positive": 20,
            "neutral": 0,
            "negative": -20,
            "very_negative": -30
        }
        base_score += sentiment_scores.get(sentiment, 0)
        
        # Objection penalty
        base_score -= objection_level * 15
        
        return max(0, min(100, base_score))

    async def get_call_recording(self, call_id: str) -> str:
        """
        Retrieve call recording URL from Retell AI
        """
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.get(
                    f"{self.base_url}/calls/{call_id}/recording",
                    headers=self.headers
                )
                response.raise_for_status()
                data = response.json()
                return data.get("recording_url", "")
        except Exception as e:
            logger.error(f"Error fetching recording for call {call_id}: {str(e)}")
            return ""
