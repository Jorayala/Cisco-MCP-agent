"""
Pydantic models for HITL (Human-in-the-Loop) API
"""

from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class ApprovalDecisionRequest(BaseModel):
    """Request to approve or reject an action"""
    decision_by: str = Field(default="user", description="Who is making the decision")
    reason: Optional[str] = Field(default="", description="Reason for the decision")


class ApprovalResponse(BaseModel):
    """Response containing approval request details"""
    id: str
    tool_name: str
    tool_args: dict
    session_id: str
    user_question: str
    status: str
    created_at: str
    updated_at: str
    decision_by: Optional[str] = None
    decision_reason: Optional[str] = None


class PendingApprovalsResponse(BaseModel):
    """Response containing list of pending approvals"""
    count: int
    approvals: List[ApprovalResponse]


