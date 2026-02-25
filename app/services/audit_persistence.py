"""
Audit Persistence Service
=========================
Saves and queries the tool-call audit log stored in SQLite.
"""

import json
import logging
from datetime import datetime, timedelta
from typing import Optional, List
from sqlalchemy.orm import Session
from models.forecast_models import AuditLog
from services.forecast_persistence import SessionLocal

logger = logging.getLogger(__name__)


def save_audit_entry(
    tool_name: str,
    tool_args: dict,
    result_preview: str,
    user_question: str,
    session_id: Optional[str] = None,
    success: bool = True,
) -> None:
    """Persist one tool-call audit entry (fire-and-forget, errors are logged but not raised)."""
    db: Session = SessionLocal()
    try:
        entry = AuditLog(
            session_id=session_id,
            user_question=user_question[:1000],
            tool_name=tool_name,
            tool_args=json.dumps(tool_args, default=str)[:2000],
            result_preview=result_preview[:500],
            success=success,
        )
        db.add(entry)
        db.commit()
    except Exception as exc:
        logger.error(f"Failed to save audit entry for tool '{tool_name}': {exc}")
        db.rollback()
    finally:
        db.close()


def get_audit_entries(
    tool_name: Optional[str] = None,
    session_id: Optional[str] = None,
    hours: int = 24,
    limit: int = 100,
) -> List[AuditLog]:
    """Return recent audit entries, newest first."""
    db: Session = SessionLocal()
    try:
        since = datetime.utcnow() - timedelta(hours=hours)
        q = db.query(AuditLog).filter(AuditLog.timestamp >= since)
        if tool_name:
            q = q.filter(AuditLog.tool_name == tool_name)
        if session_id:
            q = q.filter(AuditLog.session_id == session_id)
        return q.order_by(AuditLog.timestamp.desc()).limit(limit).all()
    finally:
        db.close()


def get_audit_stats(hours: int = 24) -> dict:
    """Return aggregated statistics over the last N hours."""
    db: Session = SessionLocal()
    try:
        since = datetime.utcnow() - timedelta(hours=hours)
        all_entries = db.query(AuditLog).filter(AuditLog.timestamp >= since).all()
        by_tool: dict = {}
        for e in all_entries:
            if e.tool_name not in by_tool:
                by_tool[e.tool_name] = {"calls": 0, "errors": 0}
            by_tool[e.tool_name]["calls"] += 1
            if not e.success:
                by_tool[e.tool_name]["errors"] += 1
        return {
            "total_calls": len(all_entries),
            "unique_tools": len(by_tool),
            "by_tool": by_tool,
            "hours": hours,
        }
    finally:
        db.close()
