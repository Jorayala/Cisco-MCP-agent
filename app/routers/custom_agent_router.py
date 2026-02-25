"""
Custom Agent Router
===================

FastAPI router for the Custom Agent endpoints.
"""

from fastapi import APIRouter, HTTPException
from schemas.custom_agent_schema import CustomAgentRequest, CustomAgentResponse
from services.custom_agent_service import CUSTOM_AGENT_SERVICE
import logging


logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)


router = APIRouter(
    prefix="/custom",
    tags=["Custom Agent"],
    responses={404: {"description": "Not found"}},
)


@router.post("/ask", response_model=CustomAgentResponse)
async def ask_custom_agent(request: CustomAgentRequest) -> CustomAgentResponse:
    """
    Ask a question to the Custom Agent.
    
    The Custom Agent uses ReAct pattern to:
    1. Reason about the question
    2. Decide which tools to use (Intersight, ACI, RAG)
    3. Execute tools and analyze results
    4. Provide a comprehensive answer
    
    Args:
        request (CustomAgentRequest): Question and optional session_id
    
    Returns:
        CustomAgentResponse: Answer with metadata
    
    Example:
        ```
        POST /custom/ask
        {
            "question": "How many servers are in Intersight and what is the ACI health?",
            "session_id": "user123"
        }
        ```
    """
    try:
        logger.info(f"Received question: {request.question[:100]}...")
        
        # Process through the agent service
        result = await CUSTOM_AGENT_SERVICE.ask(
            question=request.question,
            session_id=request.session_id
        )
        
        # Return formatted response
        return CustomAgentResponse(
            answer=result["answer"],
            tools_used=result.get("tools_used", []),
            session_id=result.get("session_id"),
            hitl_pending=result.get("hitl_pending", False),
            approval_id=result.get("approval_id"),
            approval_tool=result.get("approval_tool"),
            approval_args=result.get("approval_args"),
        )
        
    except Exception as e:
        logger.error(f"Error in ask_custom_agent: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Error processing question: {str(e)}"
        )


@router.get("/health")
async def health_check():
    """
    Health check endpoint.
    
    Returns:
        dict: Status information
    """
    return {
        "status": "healthy",
        "service": "Custom Agent",
        "version": "1.0.0"
    }






