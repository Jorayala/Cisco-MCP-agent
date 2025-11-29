"""
Custom Agent API Schemas
=========================

Pydantic models for request/response validation.
"""

from pydantic import BaseModel, Field
from typing import Optional


class CustomAgentRequest(BaseModel):
    """Request schema for custom agent queries."""
    
    question: str = Field(
        ...,
        description="The question or command for the custom agent",
        min_length=1,
        examples=[
            "How many servers are in Intersight?",
            "What is the ACI fabric health?",
            "Show me critical alarms",
            "List tenants in Production"
        ]
    )
    
    session_id: Optional[str] = Field(
        default=None,
        description="Optional session ID for conversation continuity"
    )


class CustomAgentResponse(BaseModel):
    """Response schema for custom agent queries."""
    
    answer: str = Field(
        ...,
        description="The agent's response"
    )
    
    tools_used: list[str] = Field(
        default_factory=list,
        description="List of tools the agent used"
    )
    
    session_id: Optional[str] = Field(
        default=None,
        description="Session ID if provided in request"
    )






