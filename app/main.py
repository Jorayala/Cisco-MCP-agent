"""
Custom Agent Backend - FastAPI Application
===========================================

Main entry point for the Custom Agent backend service.
This service exposes a ReAct agent with access to:
- Cisco Intersight tools
- Cisco ACI tools  
- RAG documentation system

FEATURES:
- ReAct agent pattern (Reasoning + Acting)
- Multiple tool integration via MCP
- CORS enabled for frontend
- Health check endpoints
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routers import custom_agent_router
from services.custom_agent_service import CUSTOM_AGENT_SERVICE
from mcp_server.config import get_server_parameters
from services.forecast_persistence import init_db
import logging


logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)


# Create FastAPI app
app = FastAPI(
    title="Custom Agent Backend - Grupo40",
    description="ReAct agent with Intersight, ACI, and RAG tools",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)


# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:3001",  # Frontend actual
        "http://127.0.0.1:3001",
        "http://localhost:5173",  # Vite default
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Include routers
app.include_router(custom_agent_router.router)


# Configure MCP server
# Use external tested MCP server (with real ACI/Intersight auth)
import os
mcp_server_path = os.getenv(
    "MCP_SERVER_PATH", 
    "/app/mcp_server/custom_server.py"  # Use the updated custom_server with forecast tools
)
logger.info(f"Using MCP server: {mcp_server_path}")
custom_agent_parameters = get_server_parameters(mcp_server_path)
CUSTOM_AGENT_SERVICE.set_server_parameters(custom_agent_parameters)


@app.on_event("startup")
async def startup_event():
    """Initialize database and other startup tasks"""
    logger.info("🚀 Initializing Cisco MCP Agent Backend...")
    init_db()  # Initialize forecast database
    logger.info("✅ Backend startup complete")


@app.get("/")
async def root():
    """Root endpoint with service information."""
    return {
        "service": "Custom Agent Backend",
        "version": "1.0.0",
        "status": "operational",
        "endpoints": {
            "ask": "/custom/ask",
            "health": "/custom/health",
            "docs": "/docs"
        }
    }


@app.get("/health")
async def health():
    """Global health check endpoint."""
    return {
        "status": "healthy",
        "service": "custom-agent-backend"
    }


if __name__ == "__main__":
    import uvicorn
    logger.info("Starting Custom Agent Backend...")
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        log_level="info"
    )

