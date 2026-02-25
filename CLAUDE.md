# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Build & Run Commands

### Full stack (Docker)
```bash
docker-compose up -d          # Start all 3 services
docker-compose down            # Stop all services
docker-compose up -d --build   # Rebuild and start
```

### Backend only (local dev)
```bash
cd app && pip install -r requirements.txt
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

### Frontend only
```bash
cd frontend && npm install
npm run dev                    # Dev server on port 5173
npm run build                  # Production build
```

### CTS service only
```bash
cd cts-service
uvicorn cts_api_service:app --host 0.0.0.0 --port 8004
```

### Tests
```bash
pytest tests/test_validation_metrics.py -v
pytest tests/test_validation_metrics.py::TestClassName::test_name -v  # Single test
```

## Project Structure

```
├── app/                              # Backend (FastAPI + LangGraph + MCP)
│   ├── main.py                       # FastAPI entry point
│   ├── Dockerfile                    # Backend container (Python 3.12)
│   ├── requirements.txt              # Python dependencies
│   ├── routers/
│   │   ├── custom_agent_router.py    # /custom/ask, /custom/health
│   │   ├── forecast_router.py        # /forecasts/* endpoints
│   │   └── hitl_router.py            # Human-in-the-loop
│   ├── services/
│   │   ├── custom_agent_service.py   # Agent orchestration (singleton)
│   │   ├── cts_forecaster.py         # HTTP client to CTS service
│   │   ├── forecast_persistence.py   # SQLite via SQLAlchemy
│   │   └── metrics_collector.py      # Intersight/ACI telemetry
│   ├── flows/
│   │   ├── custom_agent.py           # LangGraph ReAct graph
│   │   └── hitl_manager.py           # Human-in-the-loop flow
│   ├── models/
│   │   ├── forecast_models.py        # ForecastRun, ForecastData ORM
│   │   └── hitl_models.py
│   ├── schemas/
│   │   └── custom_agent_schema.py    # Pydantic request/response
│   └── mcp_server/
│       ├── custom_server.py          # 13 MCP tools (FastMCP)
│       └── config.py                 # MCP subprocess config
├── frontend/                         # React UI (TypeScript + Vite)
│   ├── src/
│   │   ├── App.tsx                   # Root component
│   │   ├── main.tsx                  # Entry point
│   │   ├── components/
│   │   │   ├── Chat.tsx              # Chat interface
│   │   │   └── Header.tsx            # Navigation
│   │   ├── config/appConfig.ts       # Backend URL, feature flags
│   │   ├── types/chat.ts             # Message types
│   │   └── styles/index.css          # TailwindCSS
│   ├── package.json
│   ├── vite.config.ts
│   └── tailwind.config.js
├── cts-service/                      # Time-series forecasting service
│   ├── cts_api_service.py            # FastAPI (port 8004)
│   └── Dockerfile                    # Python 3.11 container
├── tests/
│   └── test_validation_metrics.py    # Forecast/anomaly validation
├── docker-compose.yml                # 3-service orchestration
└── .env                              # Credentials & config
```

## Architecture

This is a conversational AI agent for managing Cisco infrastructure (Intersight + ACI) with forecasting capabilities.

**Three Docker services** orchestrated via `docker-compose.yml`:
- **custom-agent-backend** (port 8002→8000): FastAPI + LangGraph ReAct agent + MCP server
- **cts-service** (port 8004): Time-series forecasting microservice (FastAPI + numpy)
- **frontend** (port 5173/3001): React + TypeScript + Vite chat UI

### Request flow
```
Frontend (React Chat) → POST /custom/ask
  → custom_agent_router → CustomAgentService.ask()
    → spawns MCP stdio subprocess (custom_server.py)
    → loads 13 MCP tools → binds to GPT-4o-mini
    → LangGraph ReAct loop (llm_node ↔ tools_node)
      → tools call Intersight/ACI APIs, CTS service, or RAG
    → returns answer + tools_used list
```

### Key layers
- **Routers** (`app/routers/`): FastAPI endpoints. `custom_agent_router.py` handles `/custom/ask`, `forecast_router.py` handles `/forecasts/*`
- **Services** (`app/services/`): Business logic. `custom_agent_service.py` orchestrates the agent, `cts_forecaster.py` is HTTP client to CTS service, `metrics_collector.py` fetches telemetry from Intersight/ACI, `forecast_persistence.py` manages SQLite via SQLAlchemy
- **Flows** (`app/flows/custom_agent.py`): LangGraph graph definition — two nodes (`llm_node`, `tools_node`) with conditional routing via `should_continue()`
- **MCP Server** (`app/mcp_server/custom_server.py`): 13 tools exposed via FastMCP — 5 Intersight, 5 ACI, 2 forecasting, 1 RAG
- **Models** (`app/models/`): SQLAlchemy ORM — `ForecastRun` and `ForecastData` tables in `forecasts.db`
- **Schemas** (`app/schemas/`): Pydantic request/response models

### Authentication
- **Intersight**: RSA-SHA256 or ECDSA-SHA256 header signing with private key (implemented in `custom_server.py` and `metrics_collector.py`)
- **ACI/APIC**: Basic auth → token stored in memory

### Demo mode
When `ALLOW_DEMO_MODE=true`, tools fall back to synthetic data if real APIs are unreachable.

## Environment Variables

Required in `.env` (loaded by docker-compose):
- `OPENAI_API_KEY` — LLM access
- `INTERSIGHT_API_KEY`, `INTERSIGHT_SECRET_KEY` — Intersight auth (RSA/EC private key with literal `\n` for newlines)
- `APIC_BASE_URL`, `APIC_USERNAME`, `APIC_PASSWORD` — ACI auth
- `MCP_SERVER_PATH` — path to MCP server script (default: `/app/mcp_server/custom_server.py`)
- `CTS_SERVICE_URL` — CTS endpoint (default: `http://cts-service:8004`)

Optional:
- `LANGCHAIN_API_KEY`, `LANGCHAIN_TRACING_V2`, `LANGCHAIN_PROJECT` — LangSmith tracing
- `ALLOW_DEMO_MODE` — enable mock data fallback

## Port Mapping

| Service | Container Port | Host Port |
|---------|---------------|-----------|
| Backend | 8000 | 8002 |
| CTS | 8004 | 8004 |
| Frontend (dev) | 5173 | 5173 |

Backend API docs available at `http://localhost:8002/docs` (Swagger) and `http://localhost:8002/redoc`.

## SLO Thresholds (forecasting)

CPU: 80%, Memory: 85%, Health Score: 75 — used by `forecast_resource_usage` tool to determine SLO violations.
