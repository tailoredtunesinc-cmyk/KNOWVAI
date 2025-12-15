"""
Quo (formerly OpenPhone) Service for KnowVA
Handles SMS messaging for no-show recovery
"""

import os
import logging
import httpx
from typing import Dict, Any

logger = logging.getLogger(__name__)


class QuoService:
    """
    Quo API integration for SMS messaging
    Used in the no-show recovery workflow
    """
    
    def __init__(self):
        self.api_key = os.getenv("QUO_API_KEY")
        self.phone_number = os.getenv("QUO_PHONE_NUMBER")
        self.base_url = "https://api.quo.com/v1"
        self.headers = {
            "Authorization": self.api_key,
            "Content-Type": "application/json"
        }
    
    async def send_sms(self, to_number: str, message: str, metadata: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Send SMS message via Quo API
        
        Args:
            to_number: Recipient phone number (+1XXXXXXXXXX)
            message: Message content (160 char recommended)
            metadata: Optional metadata for tracking
            
        Returns:
            Response with message ID and status
        """
        try:
            payload = {
                "from": self.phone_number,
                "to": [to_number],
                "content": message
            }
            
            # Add metadata if provided
            if metadata:
                payload["metadata"] = metadata
            
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    f"{self.base_url}/messages",
                    json=payload,
                    headers=self.headers
                )
                response.raise_for_status()
                data = response.json()
                
                logger.info(f"SMS sent to {to_number}: {data.get('id')}")
                
                return {
                    "success": True,
                    "message_id": data.get("id"),
                    "status": data.get("status"),
                    "to": to_number,
                    "from": self.phone_number
                }
                
        except Exception as e:
            logger.error(f"Error sending SMS to {to_number}: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "to": to_number
            }
    
    async def get_message_status(self, message_id: str) -> Dict[str, Any]:
        """
        Check status of a sent message
        
        Args:
            message_id: The message ID returned from send_sms
            
        Returns:
            Message status information
        """
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.get(
                    f"{self.base_url}/messages/{message_id}",
                    headers=self.headers
                )
                response.raise_for_status()
                return response.json()
                
        except Exception as e:
            logger.error(f"Error getting message status: {str(e)}")
            return {"error": str(e)}
    
    async def list_phone_numbers(self) -> list:
        """
        List all phone numbers in your Quo account
        Useful for setup and verification
        """
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.get(
                    f"{self.base_url}/phone-numbers",
                    headers=self.headers
                )
                response.raise_for_status()
                data = response.json()
                return data.get("data", [])
                
        except Exception as e:
            logger.error(f"Error listing phone numbers: {str(e)}")
            return []
    
    async def create_contact(self, phone_number: str, name: str = None, email: str = None) -> Dict[str, Any]:
        """
        Create or update a contact in Quo
        
        Args:
            phone_number: Contact's phone number
            name: Contact's name
            email: Contact's email
            
        Returns:
            Contact information
        """
        try:
            payload = {
                "phoneNumbers": [{"value": phone_number}]
            }
            
            if name:
                payload["firstName"] = name.split()[0] if " " in name else name
                if " " in name:
                    payload["lastName"] = " ".join(name.split()[1:])
            
            if email:
                payload["emails"] = [{"value": email}]
            
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    f"{self.base_url}/contacts",
                    json=payload,
                    headers=self.headers
                )
                response.raise_for_status()
                return response.json()
                
        except Exception as e:
            logger.error(f"Error creating contact: {str(e)}")
            return {"error": str(e)}
    
    async def send_recovery_sms(
        self,
        lead_id: str,
        to_number: str,
        attempt_number: int,
        company_name: str = None
    ) -> Dict[str, Any]:
        """
        Send no-show recovery SMS with appropriate messaging
        
        Args:
            lead_id: The lead's ID for tracking
            to_number: Recipient phone number
            attempt_number: Which recovery attempt (1, 2, or 3)
            company_name: Lead's company name
            
        Returns:
            SMS send result
        """
        
        # Recovery messages based on attempt number
        messages = {
            1: f"Hi{' ' + company_name if company_name else ''}! We tried reaching you about your website analysis. Found some quick wins worth discussing. Available for a brief call? -KnowVA",
            2: f"Following up on our outreach to {company_name or 'you'}. Our website analysis revealed 3 high-impact improvements. Still interested? Reply YES for details. -KnowVA",
            3: f"Last follow-up{' ' + company_name if company_name else ''}: Your website analysis shows significant opportunity. If you'd like to discuss, reply INTERESTED. Otherwise, we'll close this inquiry. -KnowVA"
        }
        
        message = messages.get(attempt_number, messages[1])
        
        metadata = {
            "lead_id": lead_id,
            "recovery_attempt": attempt_number,
            "campaign": "no_show_recovery",
            "source": "knowva"
        }
        
        return await self.send_sms(to_number, message, metadata)
    
    async def handle_incoming_sms(self, webhook_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Handle incoming SMS webhook from Quo
        Process responses to recovery messages
        
        Args:
            webhook_data: Webhook payload from Quo
            
        Returns:
            Processed response data
        """
        try:
            message_content = webhook_data.get("content", "").lower().strip()
            from_number = webhook_data.get("from")
            metadata = webhook_data.get("metadata", {})
            lead_id = metadata.get("lead_id")
            
            # Detect positive responses
            positive_keywords = ["yes", "interested", "sure", "okay", "call me", "schedule"]
            is_positive = any(keyword in message_content for keyword in positive_keywords)
            
            # Detect negative responses  
            negative_keywords = ["no", "not interested", "stop", "remove", "unsubscribe"]
            is_negative = any(keyword in message_content for keyword in negative_keywords)
            
            return {
                "lead_id": lead_id,
                "from_number": from_number,
                "message": message_content,
                "response_type": "positive" if is_positive else "negative" if is_negative else "neutral",
                "requires_callback": is_positive,
                "opt_out": is_negative
            }
            
        except Exception as e:
            logger.error(f"Error handling incoming SMS: {str(e)}")
            return {"error": str(e)}
