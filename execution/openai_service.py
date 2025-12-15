"""
OpenAI Service for KnowVA
Handles AI orchestration using OpenAI GPT-4
"""

import os
import logging
from typing import Dict, Any, List
from openai import AsyncOpenAI

logger = logging.getLogger(__name__)


class OpenAIOrchestrator:
    """
    OpenAI-based orchestration for KnowVA
    Replaces Gemini with GPT-4 for sales pitch generation and decision making
    """
    
    def __init__(self):
        self.api_key = os.getenv("OPENAI_API_KEY")
        self.model = os.getenv("OPENAI_MODEL", "gpt-4")
        self.client = AsyncOpenAI(api_key=self.api_key)
        
    async def generate_sales_pitch(
        self,
        lead_data: Dict[str, Any],
        enrichment_data: Dict[str, Any],
        design_analysis: Dict[str, Any]
    ) -> str:
        """
        Generate personalized sales pitch using 70/30 rule
        70% pain points, 30% design aesthetics
        """
        
        # Construct prompt following directives/03_orchestration_sop.md
        prompt = self._construct_pitch_prompt(lead_data, enrichment_data, design_analysis)
        
        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": self._get_system_prompt()
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.7,
                max_tokens=1000
            )
            
            pitch = response.choices[0].message.content
            logger.info(f"Generated sales pitch for lead")
            return pitch
            
        except Exception as e:
            logger.error(f"Error generating pitch: {str(e)}")
            return self._get_fallback_pitch()
    
    def _get_system_prompt(self) -> str:
        """System prompt defining the AI's role and constraints"""
        return """You are a high-ticket B2B sales AI for KnowVA, a premium voice AI agency.

Your role:
- Analyze prospect websites to identify pain points and opportunities
- Generate personalized, consultative sales pitches
- Follow the 70/30 rule: 70% focus on business pain points, 30% on design aesthetics
- Maintain authority and scarcity (limited availability, high-value positioning)
- Be direct, professional, and value-focused

Constraints:
- Never quote prices below $10,000
- Always position as a strategic partner, not a vendor
- Focus on ROI and business outcomes
- Use specific examples from their website analysis
- Keep pitch concise and impactful (under 2 minutes when spoken)

Tone:
- Confident but not arrogant
- Consultative, not pushy
- Data-driven and specific
- Professional and authoritative"""

    def _construct_pitch_prompt(
        self,
        lead_data: Dict[str, Any],
        enrichment_data: Dict[str, Any],
        design_analysis: Dict[str, Any]
    ) -> str:
        """Construct the pitch generation prompt"""
        
        company = lead_data.get('company_name', 'your company')
        website = lead_data.get('website_url', '')
        intent = lead_data.get('intent', 'business growth')
        
        # Extract pain points
        pain_points = design_analysis.get('pain_points', [])
        performance_score = design_analysis.get('performance_score', 0)
        mobile_responsive = design_analysis.get('mobile_responsive', False)
        
        # Extract enrichment insights
        tech_stack = enrichment_data.get('tech_stack', [])
        has_ecommerce = enrichment_data.get('has_ecommerce', False)
        business_signals = enrichment_data.get('business_signals', {})
        
        prompt = f"""Generate a personalized sales pitch for {company}.

CONTEXT:
- Website: {website}
- Stated Intent: {intent}
- Technology Stack: {', '.join(tech_stack) if tech_stack else 'Unknown'}
- E-commerce: {'Yes' if has_ecommerce else 'No'}
- Performance Score: {performance_score}/100
- Mobile Responsive: {'Yes' if mobile_responsive else 'No'}

PAIN POINTS IDENTIFIED (Focus 70% here):
{self._format_pain_points(pain_points)}

DESIGN OPPORTUNITIES (Focus 30% here):
- Color Palette: {design_analysis.get('color_palette', {}).get('primary_colors', [])}
- Accessibility Score: {design_analysis.get('accessibility_score', 0)}/100
- Performance Issues: {'Slow load times' if performance_score < 70 else 'Acceptable performance'}

BUSINESS SIGNALS:
{self._format_business_signals(business_signals)}

Generate a compelling 90-second sales pitch that:
1. Opens with a specific pain point from their website
2. Positions KnowVA as the solution (Voice AI + Strategic Partnership)
3. Uses the 70/30 rule (pain vs. design)
4. Ends with a clear call-to-action
5. Maintains authority and scarcity

The pitch should be conversational and ready to be spoken by our AI voice agent."""

        return prompt
    
    def _format_pain_points(self, pain_points: List[str]) -> str:
        """Format pain points for prompt"""
        if not pain_points:
            return "- No significant pain points detected"
        return "\n".join([f"- {point}" for point in pain_points])
    
    def _format_business_signals(self, signals: Dict[str, Any]) -> str:
        """Format business signals for prompt"""
        formatted = []
        if signals.get('has_pricing_page'):
            formatted.append("- Active pricing page (ready to transact)")
        if signals.get('has_contact_form'):
            formatted.append("- Contact form present (open to inquiries)")
        if signals.get('has_testimonials'):
            formatted.append("- Social proof visible (values credibility)")
        if not formatted:
            formatted.append("- Limited business signals detected")
        return "\n".join(formatted)
    
    def _get_fallback_pitch(self) -> str:
        """Fallback pitch if AI generation fails"""
        return """Hi, this is KnowVA's AI assistant calling about your website and business growth opportunities. 

We've analyzed your online presence and identified several areas where our Voice AI solutions could significantly impact your customer engagement and conversion rates.

Our platform combines cutting-edge AI with strategic positioning to help B2B companies like yours scale their customer interactions while maintaining a premium, consultative approach.

I'd love to share some specific insights we've uncovered about your website and discuss how we can help you capture more high-value opportunities.

Would you be open to a brief strategic conversation about what we found?"""

    async def analyze_objection(self, transcript: str, objection_text: str) -> Dict[str, Any]:
        """
        Analyze customer objection and suggest response strategy
        """
        prompt = f"""Analyze this customer objection and provide a strategic response.

TRANSCRIPT CONTEXT:
{transcript[-500:]}  # Last 500 chars for context

OBJECTION:
{objection_text}

Provide:
1. Objection Type (price, timing, authority, need)
2. Severity (1-3, where 3 is hardest to overcome)
3. Recommended Response Strategy
4. Next Best Action (continue, nurture, qualify, disqualify)

Format as JSON."""

        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are a B2B sales strategist analyzing customer objections."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.3,
                max_tokens=500
            )
            
            import json
            analysis = json.loads(response.choices[0].message.content)
            return analysis
            
        except Exception as e:
            logger.error(f"Error analyzing objection: {str(e)}")
            return {
                "objection_type": "unknown",
                "severity": 2,
                "recommended_response": "Acknowledge concern and focus on value",
                "next_action": "nurture"
            }

    async def generate_follow_up_message(
        self,
        lead_data: Dict[str, Any],
        call_summary: Dict[str, Any],
        channel: str  # SMS, Email, or Call
    ) -> str:
        """
        Generate personalized follow-up message for no-show recovery
        """
        company = lead_data.get('company_name', 'there')
        objection_level = call_summary.get('objection_level', 0)
        sentiment = call_summary.get('sentiment', 'neutral')
        
        prompt = f"""Generate a {channel} follow-up message for a prospect.

CONTEXT:
- Company: {company}
- Call Outcome: {call_summary.get('call_status', 'no_answer')}
- Sentiment: {sentiment}
- Objection Level: {objection_level}/3

CHANNEL: {channel}
{'Character limit: 160 (SMS)' if channel == 'SMS' else 'Professional email format' if channel == 'Email' else 'Conversational phone script'}

Generate a compelling follow-up that:
1. References the previous interaction (if any)
2. Adds new value or insight
3. Creates urgency without being pushy
4. Ends with clear next step

Tone: Professional, value-focused, consultative"""

        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are a B2B follow-up message specialist."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.8,
                max_tokens=300 if channel == "SMS" else 600
            )
            
            message = response.choices[0].message.content
            return message
            
        except Exception as e:
            logger.error(f"Error generating follow-up: {str(e)}")
            return self._get_fallback_followup(channel, company)
    
    def _get_fallback_followup(self, channel: str, company: str) -> str:
        """Fallback follow-up messages"""
        if channel == "SMS":
            return f"Hi {company}, following up on our call about your website performance. Found 3 quick wins. Worth 15 min? -KnowVA"
        elif channel == "Email":
            return f"""Subject: Quick website insights for {company}

Hi there,

Following up on our previous outreach about {company}'s online presence.

We've identified several high-impact opportunities that could significantly improve your customer engagement and conversion rates.

Would you be open to a brief 15-minute call to discuss what we found?

Best regards,
KnowVA Team"""
        else:  # Call script
            return f"Hi, calling back about {company}'s website analysis. We've uncovered some interesting insights I think you'll want to hear about. Do you have a quick moment?"
