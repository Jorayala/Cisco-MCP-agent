"""
Human-in-the-Loop (HITL) Manager
=================================

Manages approval requests for critical actions that require human supervision.
Uses in-memory storage for simplicity (can be replaced with Redis/DB for production).
"""

from typing import Dict, Optional, List
from datetime import datetime
import uuid
import logging
from enum import Enum

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ApprovalStatus(str, Enum):
    """Status of an approval request"""
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    EXPIRED = "expired"


class ApprovalRequest:
    """
    Represents a request for human approval of a critical action.
    """
    
    def __init__(
        self, 
        tool_name: str, 
        tool_args: dict, 
        session_id: str,
        user_question: str
    ):
        self.id = str(uuid.uuid4())
        self.tool_name = tool_name
        self.tool_args = tool_args
        self.session_id = session_id
        self.user_question = user_question
        self.status = ApprovalStatus.PENDING
        self.created_at = datetime.now()
        self.updated_at = datetime.now()
        self.decision_by = None
        self.decision_reason = None
    
    def approve(self, decision_by: str = "user", reason: str = ""):
        """Approve the action"""
        self.status = ApprovalStatus.APPROVED
        self.updated_at = datetime.now()
        self.decision_by = decision_by
        self.decision_reason = reason
        logger.info(f"✅ Approval {self.id} APPROVED by {decision_by}")
    
    def reject(self, decision_by: str = "user", reason: str = ""):
        """Reject the action"""
        self.status = ApprovalStatus.REJECTED
        self.updated_at = datetime.now()
        self.decision_by = decision_by
        self.decision_reason = reason
        logger.info(f"❌ Approval {self.id} REJECTED by {decision_by}")
    
    def to_dict(self) -> dict:
        """Convert to dictionary for API responses"""
        return {
            "id": self.id,
            "tool_name": self.tool_name,
            "tool_args": self.tool_args,
            "session_id": self.session_id,
            "user_question": self.user_question,
            "status": self.status.value,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
            "decision_by": self.decision_by,
            "decision_reason": self.decision_reason
        }


class HITLManager:
    """
    Manages Human-in-the-Loop approval requests.
    
    This is a singleton that maintains an in-memory store of approval requests.
    For production, this should be replaced with a persistent store (Redis, DB, etc.)
    """
    
    _instance = None
    
    # Tools that require human approval
    CRITICAL_TOOLS = {
        "create_tenant",
        "create_intersight_server_profile"
    }
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(HITLManager, cls).__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
        
        self._approvals: Dict[str, ApprovalRequest] = {}
        self._initialized = True
        logger.info("🔐 HITLManager initialized")
        logger.info(f"🚨 Critical tools requiring approval: {', '.join(self.CRITICAL_TOOLS)}")
    
    def is_critical_tool(self, tool_name: str) -> bool:
        """Check if a tool requires human approval"""
        return tool_name in self.CRITICAL_TOOLS
    
    def create_approval_request(
        self, 
        tool_name: str, 
        tool_args: dict,
        session_id: str,
        user_question: str
    ) -> ApprovalRequest:
        """
        Create a new approval request for a critical action.
        
        Args:
            tool_name: Name of the tool being requested
            tool_args: Arguments to pass to the tool
            session_id: Session ID for the conversation
            user_question: The original user question
        
        Returns:
            ApprovalRequest: The created request
        """
        request = ApprovalRequest(tool_name, tool_args, session_id, user_question)
        self._approvals[request.id] = request
        
        logger.warning(f"🚨 CRITICAL ACTION REQUIRES APPROVAL: {tool_name}")
        logger.info(f"   Request ID: {request.id}")
        logger.info(f"   Session ID: {session_id}")
        logger.info(f"   Arguments: {tool_args}")
        
        return request
    
    def get_approval_request(self, approval_id: str) -> Optional[ApprovalRequest]:
        """Get an approval request by ID"""
        return self._approvals.get(approval_id)
    
    def get_pending_approvals(self, session_id: Optional[str] = None) -> List[ApprovalRequest]:
        """
        Get all pending approval requests.
        
        Args:
            session_id: Optional filter by session ID
        
        Returns:
            List of pending ApprovalRequests
        """
        pending = [
            req for req in self._approvals.values() 
            if req.status == ApprovalStatus.PENDING
        ]
        
        if session_id:
            pending = [req for req in pending if req.session_id == session_id]
        
        return pending
    
    def approve_request(
        self, 
        approval_id: str, 
        decision_by: str = "user",
        reason: str = ""
    ) -> bool:
        """
        Approve a pending request.
        
        Args:
            approval_id: ID of the request to approve
            decision_by: Who made the decision
            reason: Optional reason for approval
        
        Returns:
            bool: True if approved, False if not found or not pending
        """
        request = self.get_approval_request(approval_id)
        
        if not request:
            logger.error(f"Approval request {approval_id} not found")
            return False
        
        if request.status != ApprovalStatus.PENDING:
            logger.error(f"Approval request {approval_id} is not pending (status: {request.status})")
            return False
        
        request.approve(decision_by, reason)
        return True
    
    def reject_request(
        self, 
        approval_id: str,
        decision_by: str = "user",
        reason: str = ""
    ) -> bool:
        """
        Reject a pending request.
        
        Args:
            approval_id: ID of the request to reject
            decision_by: Who made the decision
            reason: Optional reason for rejection
        
        Returns:
            bool: True if rejected, False if not found or not pending
        """
        request = self.get_approval_request(approval_id)
        
        if not request:
            logger.error(f"Approval request {approval_id} not found")
            return False
        
        if request.status != ApprovalStatus.PENDING:
            logger.error(f"Approval request {approval_id} is not pending (status: {request.status})")
            return False
        
        request.reject(decision_by, reason)
        return True


# Singleton instance
hitl_manager = HITLManager()


