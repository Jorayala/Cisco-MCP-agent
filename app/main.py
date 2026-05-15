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

import os
import sys

# Lab-only: corporate SSL inspection breaks TLS to api.openai.com. Must run BEFORE imports that init SSL.
# Also: after changing .env, use `docker compose up -d --force-recreate custom-agent-backend` (not `docker restart`).
def _apply_openai_ssl_lab_bypass() -> None:
    raw = (os.getenv("OPENAI_SSL_VERIFY") or "true").strip().lower()
    if raw in ("0", "false", "no", "off"):
        import ssl

        ssl._create_default_https_context = ssl._create_unverified_context  # noqa: S506 — intentional lab bypass
        print(
            "WARNING: OPENAI_SSL_VERIFY=false — all HTTPS in this process uses unverified TLS (lab only).",
            file=sys.stderr,
        )


_apply_openai_ssl_lab_bypass()

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from starlette.responses import Response
from prometheus_client import generate_latest, CONTENT_TYPE_LATEST
from routers import custom_agent_router, forecast_router
from routers import audit_router, hitl_router
from middleware.observability import ObservabilityMiddleware
from services.custom_agent_service import CUSTOM_AGENT_SERVICE
from mcp_server.config import get_server_parameters
from services.forecast_persistence import init_db
from pydantic import BaseModel
from openai import AsyncOpenAI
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


# Observability middleware (must be added before CORS so it wraps everything)
app.add_middleware(ObservabilityMiddleware)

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
app.include_router(forecast_router.router, prefix="/forecasts", tags=["Forecasts"])
app.include_router(audit_router.router)
app.include_router(hitl_router.router)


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


@app.get("/metrics", include_in_schema=False)
async def metrics():
    """Prometheus metrics endpoint — scraped every 15 s by Prometheus."""
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)


# ── RAG endpoint ──────────────────────────────────────────────────────────────
class RagRequest(BaseModel):
    question: str

RAG_SYSTEM_PROMPT = """You are a technical documentation assistant specializing in Cisco infrastructure.
You have deep expertise in:

CISCO INTERSIGHT:
- Server profiles and server profile templates
- Policies: BIOS, Boot Order, Firmware, LAN Connectivity, SAN Connectivity, Storage, NTP, SNMP, SSH, LDAP, Local User, Power, Thermal, vMedia, Persistent Memory
- Pools: IP, MAC, UUID, WWNN, WWPN, IQN
- Intersight Managed Mode (IMM) vs Standalone mode
- UCS X-Series, B-Series, C-Series servers
- Intersight API authentication (API Key ID + Secret Key, RSA and EC key support)
- Targets and device claims
- Alarms, events, and health scores
- Intersight Kubernetes Service (IKS) and cloud-native features

CISCO ACI (Application Centric Infrastructure):
- Tenants, VRFs, Bridge Domains, Subnets
- Application Profiles, Endpoint Groups (EPGs)
- Contracts, Subjects, and Filters (security policy model)
- Leaf/Spine fabric topology and APIC controllers
- Logical vs physical domains
- VMM integration (VMware, HyperV)
- APIC REST API and object model (APIC MIM)
- Fabric health scores, faults, and events
- Microsegmentation and external connectivity (L3Out)
- Service graphs and L4-L7 services

Answer questions clearly and technically. If asked about a concept, explain it with context.
If asked about a procedure, provide step-by-step guidance.
Always be concise but complete."""

@app.post("/ask_rag", tags=["RAG"])
async def ask_rag(request: RagRequest):
    """RAG documentation endpoint — answers questions about Cisco Intersight and ACI."""
    try:
        client = AsyncOpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        response = await client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": RAG_SYSTEM_PROMPT},
                {"role": "user", "content": request.question}
            ],
            temperature=0.2,
            max_tokens=800,
        )
        answer = response.choices[0].message.content
        return {"answer": answer, "source": "cisco-docs-rag"}
    except Exception as e:
        logger.error(f"RAG endpoint error: {e}")
        return {"answer": f"Error retrieving documentation: {str(e)}", "source": "error"}


if __name__ == "__main__":
    import uvicorn
    logger.info("Starting Custom Agent Backend...")
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        log_level="info"
    )

