"""
Audit Router
============
Endpoints for querying the tool-call audit log.

GET /audit/         - List recent audit entries
GET /audit/stats    - Aggregated stats by tool
"""

from fastapi import APIRouter, Query
from typing import Optional
from services.audit_persistence import get_audit_entries, get_audit_stats

router = APIRouter(prefix="/audit", tags=["Audit"])


@router.get("/")
async def list_audit_entries(
    tool_name: Optional[str] = Query(None, description="Filter by tool name"),
    session_id: Optional[str] = Query(None, description="Filter by session ID"),
    hours: int = Query(24, ge=1, le=720, description="Look-back window in hours"),
    limit: int = Query(100, ge=1, le=500),
):
    """Return recent tool-call audit entries, newest first."""
    entries = get_audit_entries(
        tool_name=tool_name,
        session_id=session_id,
        hours=hours,
        limit=limit,
    )
    return [
        {
            "id": e.id,
            "session_id": e.session_id,
            "user_question": e.user_question,
            "tool_name": e.tool_name,
            "tool_args": e.tool_args,
            "result_preview": e.result_preview,
            "success": e.success,
            "timestamp": e.timestamp.isoformat() if e.timestamp else None,
        }
        for e in entries
    ]


@router.get("/stats")
async def audit_stats(
    hours: int = Query(24, ge=1, le=720, description="Look-back window in hours"),
):
    """Return aggregated call counts per tool."""
    return get_audit_stats(hours=hours)
