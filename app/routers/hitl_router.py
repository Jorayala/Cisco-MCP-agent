"""
HITL (Human-in-the-Loop) Router
================================

API endpoints for managing approval requests for critical actions.
"""

from fastapi import APIRouter, HTTPException, Query
from typing import Optional, List
from flows.hitl_manager import hitl_manager, ApprovalStatus
from models.hitl_models import (
    ApprovalDecisionRequest,
    ApprovalResponse,
    PendingApprovalsResponse
)
from services.observability import hitl_decisions_total, hitl_pending_gauge, splunk
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/hitl", tags=["HITL"])


@router.get("/approvals/pending", response_model=PendingApprovalsResponse)
async def get_pending_approvals(
    session_id: Optional[str] = Query(None, description="Filter by session ID")
):
    """
    Get all pending approval requests.
    
    This endpoint is used by the frontend to show actions waiting for human approval.
    
    Args:
        session_id: Optional filter by session ID
    
    Returns:
        PendingApprovalsResponse: List of pending approvals
    """
    try:
        pending_requests = hitl_manager.get_pending_approvals(session_id=session_id)
        
        approvals = [
            ApprovalResponse(**req.to_dict()) 
            for req in pending_requests
        ]
        
        logger.info(f"Retrieved {len(approvals)} pending approval requests")
        
        return PendingApprovalsResponse(
            count=len(approvals),
            approvals=approvals
        )
    
    except Exception as e:
        logger.error(f"Error retrieving pending approvals: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/approvals/{approval_id}", response_model=ApprovalResponse)
async def get_approval_request(approval_id: str):
    """
    Get details of a specific approval request.
    
    Args:
        approval_id: ID of the approval request
    
    Returns:
        ApprovalResponse: Approval request details
    """
    try:
        request = hitl_manager.get_approval_request(approval_id)
        
        if not request:
            raise HTTPException(
                status_code=404, 
                detail=f"Approval request {approval_id} not found"
            )
        
        return ApprovalResponse(**request.to_dict())
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving approval request {approval_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/approvals/{approval_id}/approve")
async def approve_action(
    approval_id: str,
    decision: ApprovalDecisionRequest
):
    """
    Approve a pending action.
    
    This will allow the agent to proceed with executing the critical tool.
    
    Args:
        approval_id: ID of the approval request
        decision: Decision details (who, reason)
    
    Returns:
        dict: Approval confirmation
    """
    try:
        success = hitl_manager.approve_request(
            approval_id=approval_id,
            decision_by=decision.decision_by,
            reason=decision.reason
        )
        
        if not success:
            request = hitl_manager.get_approval_request(approval_id)
            if not request:
                raise HTTPException(
                    status_code=404,
                    detail=f"Approval request {approval_id} not found"
                )
            else:
                raise HTTPException(
                    status_code=400,
                    detail=f"Cannot approve request in status: {request.status}"
                )
        
        logger.info(f"✅ Approval {approval_id} approved by {decision.decision_by}")

        # Observability
        hitl_decisions_total.labels(decision="approved").inc()
        hitl_pending_gauge.dec()
        req = hitl_manager.get_approval_request(approval_id)
        splunk.send_event("hitl_decision", {
            "approval_id": approval_id,
            "decision": "approved",
            "decision_by": decision.decision_by,
            "tool_name": req.tool_name if req else None,
            "session_id": req.session_id if req else None,
        })

        return {
            "status": "approved",
            "approval_id": approval_id,
            "message": "Action approved successfully. Agent will continue execution.",
            "decision_by": decision.decision_by,
            "reason": decision.reason
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error approving request {approval_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/approvals/{approval_id}/reject")
async def reject_action(
    approval_id: str,
    decision: ApprovalDecisionRequest
):
    """
    Reject a pending action.
    
    This will cancel the execution and return a message to the user.
    
    Args:
        approval_id: ID of the approval request
        decision: Decision details (who, reason)
    
    Returns:
        dict: Rejection confirmation
    """
    try:
        success = hitl_manager.reject_request(
            approval_id=approval_id,
            decision_by=decision.decision_by,
            reason=decision.reason
        )
        
        if not success:
            request = hitl_manager.get_approval_request(approval_id)
            if not request:
                raise HTTPException(
                    status_code=404,
                    detail=f"Approval request {approval_id} not found"
                )
            else:
                raise HTTPException(
                    status_code=400,
                    detail=f"Cannot reject request in status: {request.status}"
                )
        
        logger.info(f"❌ Approval {approval_id} rejected by {decision.decision_by}")

        # Observability
        hitl_decisions_total.labels(decision="rejected").inc()
        hitl_pending_gauge.dec()
        req = hitl_manager.get_approval_request(approval_id)
        splunk.send_event("hitl_decision", {
            "approval_id": approval_id,
            "decision": "rejected",
            "decision_by": decision.decision_by,
            "tool_name": req.tool_name if req else None,
            "session_id": req.session_id if req else None,
        })

        return {
            "status": "rejected",
            "approval_id": approval_id,
            "message": "Action rejected. Agent execution cancelled.",
            "decision_by": decision.decision_by,
            "reason": decision.reason
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error rejecting request {approval_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/stats")
async def get_hitl_stats():
    """
    Get statistics about approval requests.
    
    Returns:
        dict: Statistics (total, pending, approved, rejected, critical tools)
    """
    try:
        all_requests = hitl_manager._approvals.values()
        
        stats = {
            "total": len(all_requests),
            "pending": sum(1 for req in all_requests if req.status == ApprovalStatus.PENDING),
            "approved": sum(1 for req in all_requests if req.status == ApprovalStatus.APPROVED),
            "rejected": sum(1 for req in all_requests if req.status == ApprovalStatus.REJECTED),
            "critical_tools": list(hitl_manager.CRITICAL_TOOLS)
        }
        
        return stats
    
    except Exception as e:
        logger.error(f"Error retrieving HITL stats: {e}")
        raise HTTPException(status_code=500, detail=str(e))


