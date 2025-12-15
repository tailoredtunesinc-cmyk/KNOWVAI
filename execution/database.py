"""
Database Manager for KnowVA
Handles PostgreSQL connections and CRUD operations
"""

import os
import asyncpg
import json
from typing import Dict, Any, Optional, List
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class DatabaseManager:
    def __init__(self):
        self.pool = None
        self.host = os.getenv("POSTGRES_HOST", "postgres")
        self.database = os.getenv("POSTGRES_DB", "knowva")
        self.user = os.getenv("POSTGRES_USER", "knowva_user")
        self.password = os.getenv("POSTGRES_PASSWORD")

    async def connect(self):
        """Initialize connection pool"""
        if not self.pool:
            self.pool = await asyncpg.create_pool(
                host=self.host,
                database=self.database,
                user=self.user,
                password=self.password,
                min_size=5,
                max_size=20
            )
            logger.info("Database connection pool created")

    async def disconnect(self):
        """Close connection pool"""
        if self.pool:
            await self.pool.close()
            logger.info("Database connection pool closed")

    async def create_lead(self, lead_data: Dict[str, Any]) -> str:
        """Create a new lead"""
        await self.connect()
        async with self.pool.acquire() as conn:
            row = await conn.fetchrow(
                """
                INSERT INTO leads (email, company_name, website_url, phone, intent)
                VALUES ($1, $2, $3, $4, $5)
                RETURNING id
                """,
                lead_data.get("email"),
                lead_data.get("company_name"),
                lead_data.get("website_url"),
                lead_data.get("phone"),
                lead_data.get("intent")
            )
            return str(row["id"])

    async def get_lead(self, lead_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve lead by ID"""
        await self.connect()
        async with self.pool.acquire() as conn:
            row = await conn.fetchrow(
                "SELECT * FROM leads WHERE id = $1",
                lead_id
            )
            return dict(row) if row else None

    async def update_lead_score(self, lead_id: str, score: int):
        """Update lead score"""
        await self.connect()
        async with self.pool.acquire() as conn:
            await conn.execute(
                "UPDATE leads SET lead_score = $1, updated_at = $2 WHERE id = $3",
                score, datetime.utcnow(), lead_id
            )

    async def save_design_analysis(
        self,
        lead_id: str,
        website_url: str,
        analysis_data: Dict[str, Any]
    ):
        """Save design analysis results"""
        await self.connect()
        async with self.pool.acquire() as conn:
            await conn.execute(
                """
                INSERT INTO design_analysis 
                (lead_id, website_url, color_palette, typography, layout_issues, 
                 mobile_responsive, performance_score, accessibility_score, 
                 pain_points, recommendations)
                VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10)
                """,
                lead_id,
                website_url,
                json.dumps(analysis_data.get("color_palette", {})),
                json.dumps(analysis_data.get("typography", {})),
                json.dumps(analysis_data.get("layout_issues", {})),
                analysis_data.get("mobile_responsive", False),
                analysis_data.get("performance_score", 0),
                analysis_data.get("accessibility_score", 0),
                analysis_data.get("pain_points", []),
                analysis_data.get("recommendations", [])
            )

    async def get_design_analysis(self, lead_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve design analysis for a lead"""
        await self.connect()
        async with self.pool.acquire() as conn:
            row = await conn.fetchrow(
                "SELECT * FROM design_analysis WHERE lead_id = $1 ORDER BY analyzed_at DESC LIMIT 1",
                lead_id
            )
            return dict(row) if row else None

    async def save_transcript(
        self,
        lead_id: str,
        call_id: str,
        transcript_data: Dict[str, Any]
    ):
        """Save call transcript"""
        await self.connect()
        async with self.pool.acquire() as conn:
            await conn.execute(
                """
                INSERT INTO call_transcripts 
                (lead_id, call_id, transcript, sentiment, objection_level, 
                 key_points, next_action, duration_seconds, call_status, started_at, ended_at)
                VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11)
                """,
                lead_id,
                call_id,
                transcript_data.get("transcript"),
                transcript_data.get("sentiment"),
                transcript_data.get("objection_level"),
                json.dumps(transcript_data.get("key_points", {})),
                transcript_data.get("next_action"),
                transcript_data.get("duration_seconds"),
                transcript_data.get("call_status"),
                transcript_data.get("started_at"),
                transcript_data.get("ended_at")
            )

    async def get_transcript(self, call_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve transcript by call ID"""
        await self.connect()
        async with self.pool.acquire() as conn:
            row = await conn.fetchrow(
                "SELECT * FROM call_transcripts WHERE call_id = $1",
                call_id
            )
            return dict(row) if row else None

    async def save_agent_context(
        self,
        lead_id: str,
        context_type: str,
        context_data: Dict[str, Any],
        priority: int = 0
    ):
        """Save agent context memory"""
        await self.connect()
        async with self.pool.acquire() as conn:
            await conn.execute(
                """
                INSERT INTO agent_context (lead_id, context_type, context_data, priority)
                VALUES ($1, $2, $3, $4)
                """,
                lead_id,
                context_type,
                json.dumps(context_data),
                priority
            )

    async def get_agent_context(self, lead_id: str) -> List[Dict[str, Any]]:
        """Retrieve all agent context for a lead"""
        await self.connect()
        async with self.pool.acquire() as conn:
            rows = await conn.fetch(
                "SELECT * FROM agent_context WHERE lead_id = $1 ORDER BY priority DESC, created_at DESC",
                lead_id
            )
            return [dict(row) for row in rows]

    async def log_webhook(self, webhook_type: str, payload: Dict[str, Any], status: str):
        """Log webhook events"""
        await self.connect()
        async with self.pool.acquire() as conn:
            await conn.execute(
                "INSERT INTO webhook_logs (webhook_type, payload, status) VALUES ($1, $2, $3)",
                webhook_type,
                json.dumps(payload),
                status
            )

    async def save_recovery_attempt(
        self,
        lead_id: str,
        attempt_number: int,
        channel: str,
        message_content: str
    ):
        """Save no-show recovery attempt"""
        await self.connect()
        async with self.pool.acquire() as conn:
            await conn.execute(
                """
                INSERT INTO recovery_attempts (lead_id, attempt_number, channel, message_content)
                VALUES ($1, $2, $3, $4)
                """,
                lead_id,
                attempt_number,
                channel,
                message_content
            )
