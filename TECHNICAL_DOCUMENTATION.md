# Cisco MCP Agent — Technical Documentation

**AI-Powered Cisco Infrastructure Management with Predictive Capabilities and Full Observability**

> Version: 2.0 | Date: February 2026 | Author: Jorge Ayala

---

## Table of Contents

1. [System Overview](#1-system-overview)
2. [Architecture Diagram](#2-architecture-diagram)
3. [Technology Stack](#3-technology-stack)
4. [Services & Port Map](#4-services--port-map)
5. [LangGraph ReAct Agent](#5-langgraph-react-agent)
6. [MCP Server — 13 Tools](#6-mcp-server--13-tools)
7. [Intersight Integration](#7-intersight-integration)
8. [ACI/APIC Integration](#8-aciapic-integration)
9. [CTS Forecasting Service](#9-cts-forecasting-service)
10. [RAG System](#10-rag-system)
11. [Human-in-the-Loop (HITL)](#11-human-in-the-loop-hitl)
12. [Observability Stack](#12-observability-stack)
13. [Data Persistence](#13-data-persistence)
14. [Frontend (React + TypeScript)](#14-frontend-react--typescript)
15. [Authentication & Security](#15-authentication--security)
16. [Docker Compose Deployment](#16-docker-compose-deployment)
17. [API Endpoints Reference](#17-api-endpoints-reference)
18. [Environment Variables](#18-environment-variables)
19. [Validation & Testing](#19-validation--testing)

---

## 1. System Overview

**Cisco MCP Agent** is a conversational AI agent built on LangGraph that lets operators manage Cisco infrastructure (Intersight + ACI) using natural language. The agent goes beyond reactive queries — it predicts resource usage hours ahead, detects anomalies, enforces human approval on critical operations, and streams operational metrics to Prometheus, Grafana, and Splunk in real time.

### Core Capabilities

| Capability | Description | Status |
|---|---|---|
| Natural language interface | Query and configure Cisco infra in plain text | Production |
| Proactive forecasting | CPU / memory / health score predictions (2–10 h) | Production |
| Anomaly detection | Z-score–based detection on live telemetry | Production |
| HITL approval gate | Human confirmation before write operations | Production |
| RAG documentation | Semantic search over Intersight/ACI docs | Production |
| Prometheus metrics | `/metrics` endpoint scraped every 15 s | Production |
| Grafana dashboard | Pre-built 7-panel dashboard, auto-provisioned | Production |
| Splunk HEC streaming | Fire-and-forget JSON events per request | Production |
| SQLite persistence | Forecast history, HITL audit trail | Production |

---

## 2. Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────────┐
│  BROWSER — React + TypeScript (Port 5173 / 3001)                    │
│  Chat UI · Forecast Dashboard · HITL approval panel                 │
└──────────────────────────┬──────────────────────────────────────────┘
                           │  HTTP POST /custom/ask
                           ▼
┌─────────────────────────────────────────────────────────────────────┐
│  BACKEND — FastAPI (Container port 8000, Host port 8002)            │
│                                                                      │
│  ┌─────────────────────────────────────────────────────────────┐   │
│  │  ObservabilityMiddleware  (every HTTP request)              │   │
│  │  • Records http_requests_total + http_request_duration      │   │
│  └──────────────────────────────┬──────────────────────────────┘   │
│                                  │                                   │
│  ┌────────────────────┐  ┌───────▼──────────────────────────────┐  │
│  │  /metrics endpoint │  │  LangGraph ReAct Agent               │  │
│  │  (Prometheus text) │  │  ┌──────────┐  ┌──────────────────┐  │  │
│  └────────────────────┘  │  │  llm     │↔│ tools / hitl      │  │  │
│                           │  │  node    │  │ node             │  │  │
│                           │  └──────────┘  └──────────────────┘  │  │
│                           └──────────────────────────────────────┘  │
│                                  │                                   │
│  ┌───────────────────────────────▼────────────────────────────────┐ │
│  │  MCP Server — 13 tools (FastMCP, stdio subprocess)            │ │
│  │  Intersight (5) · ACI (5) · Forecasting (2) · RAG (1)        │ │
│  └──────┬──────────────┬───────────────────┬──────────────────┬──┘ │
│         │              │                   │                  │     │
│         ▼              ▼                   ▼                  ▼     │
│   Intersight      ACI/APIC          CTS Service        RAG Service  │
│   REST API        REST API          Port 8004          Port 8001     │
│   (RSA/ECDSA)     (Basic Auth)      (Statistical)      (ChromaDB)   │
│                                                                      │
│  ┌─────────────────────────────────────────────────────────────┐   │
│  │  Observability output (fire-and-forget)                     │   │
│  │  • Prometheus metrics in-process                            │   │
│  │  • Splunk HEC — HTTP POST per event (asyncio.create_task)  │   │
│  └─────────────────────────────────────────────────────────────┘   │
│                                                                      │
│  ┌─────────────────────────────────────────────────────────────┐   │
│  │  SQLite  (forecasts.db)                                     │   │
│  │  forecast_runs · forecast_data · audit_log                  │   │
│  └─────────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────────┘
          │                          │
          ▼                          ▼
┌─────────────────┐        ┌──────────────────────┐
│  Prometheus     │        │  Splunk Enterprise    │
│  Port 9090      │        │  Index: amer_intersight│
│  Scrapes /metrics│       │  HEC Port 8088        │
│  every 15 s     │        └──────────────────────┘
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Grafana        │
│  Port 3000      │
│  Auto-provisioned│
│  dashboard      │
└─────────────────┘
```

---

## 3. Technology Stack

### Backend

| Component | Technology | Version | Purpose |
|---|---|---|---|
| Web framework | FastAPI | 0.115.6 | API server |
| ASGI server | Uvicorn | 0.34.0 | Async runtime |
| Agent orchestration | LangGraph | 0.2.60 | ReAct graph |
| LLM integration | LangChain | 0.3.27 | LLM abstractions |
| LLM model | GPT-4o-mini (OpenAI) | — | Reasoning + synthesis |
| Tool protocol | FastMCP | ≥0.3.0 | MCP tool server |
| MCP adapter | langchain-mcp-adapters | ≥0.1.3 | LangGraph ↔ MCP |
| HTTP client | httpx | 0.28.1 | Async HTTP calls |
| Crypto | cryptography | 42.0.5 | RSA/ECDSA signing |
| ORM | SQLAlchemy | 2.0.30 | SQLite persistence |
| Metrics | prometheus-client | 0.21.0 | Prometheus export |
| Validation | Pydantic | 2.10.4 | Request/response models |
| Tracing | LangSmith | — | Agent observability |

### Frontend

| Component | Technology | Purpose |
|---|---|---|
| UI framework | React 18 | Chat interface |
| Language | TypeScript | Type safety |
| Build tool | Vite | Fast dev server |
| Styling | TailwindCSS | Utility-first CSS |
| Charts | recharts | Forecast area chart |
| Markdown | react-markdown | Agent response rendering |

### Infrastructure

| Component | Technology | Purpose |
|---|---|---|
| Containerization | Docker + Docker Compose | Service orchestration |
| Metrics store | Prometheus v2.55 | Time-series metrics |
| Visualization | Grafana 11.3 | Dashboards |
| Log aggregation | Splunk Enterprise | SIEM / compliance |
| Database | SQLite | Local persistence |

---

## 4. Services & Port Map

| Service | Container Port | Host Port | Description |
|---|---|---|---|
| `custom-agent-backend` | 8000 | 8002 | FastAPI + LangGraph agent |
| `cts-service` | 8004 | 8004 | Statistical forecasting microservice |
| `prometheus` | 9090 | 9090 | Metrics collection |
| `grafana` | 3000 | 3000 | Dashboards |
| Frontend (dev) | 5173 | 5173 | React dev server |
| RAG Service (external) | 8001 | 8001 | ChromaDB + LLM (not in compose) |
| Splunk HEC (external) | 8088 | — | Splunk HTTP Event Collector |

---

## 5. LangGraph ReAct Agent

### Graph Architecture

```
START
  │
  ▼
┌──────────────────────────────────────────────────────────┐
│  llm_node                                                │
│  • Receives conversation state + system prompt           │
│  • Calls GPT-4o-mini with bound MCP tools                │
│  • Returns AIMessage (may include tool_calls)            │
└──────────────────────┬───────────────────────────────────┘
                       │
           ┌───────────▼────────────────┐
           │   should_continue()         │
           │   Literal["tools","hitl","end"]│
           └────┬──────────┬────────────┘
                │ "tools"  │ "hitl"    │ "end"
                ▼          ▼           ▼
       ┌──────────┐ ┌──────────┐   ┌─────┐
       │tools_node│ │hitl_node │   │ END │
       │ToolNode  │ │Creates   │   └─────┘
       │executes  │ │ApprovalRq│
       │MCP calls │ │Pauses    │
       └────┬─────┘ └────┬─────┘
            │             │
            └──────┬──────┘
                   │ (both return to llm_node)
                   ▼
               llm_node
```

### AgentState

```python
class AgentState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], operator.add]
    tools_used: list[str]
    session_id: str
    hitl_pending: bool
    approval_id: Optional[str]
```

### Routing Logic — `should_continue()`

```python
def should_continue(state: AgentState) -> Literal["tools", "hitl", "end"]:
    last_message = state["messages"][-1]

    if not last_message.tool_calls:
        return "end"

    # Check if any tool call is critical and needs approval
    for tc in last_message.tool_calls:
        tool_name = tc["name"]
        if hitl_manager.is_critical_tool(tool_name):
            # Skip approval if session already has a matching bypass
            if not hitl_manager.has_bypass(state["session_id"], tool_name):
                return "hitl"

    return "tools"
```

### HITL Node

When `should_continue()` returns `"hitl"`, the graph routes to `hitl_node`:

1. Creates an `ApprovalRequest` with tool name, args, and session context
2. Stores it in `HITLManager` (in-memory singleton)
3. Injects a `ToolMessage` stub so the LLM knows approval is pending
4. Sets `state["hitl_pending"] = True` and `state["approval_id"] = <uuid>`
5. Returns to `llm_node`, which generates a response telling the frontend to wait

The agent response includes:
```json
{
  "answer": "I need human approval before creating this tenant...",
  "hitl_pending": true,
  "approval_id": "uuid-here",
  "tools_used": ["create_tenant"]
}
```

The frontend polls `/hitl/approvals/{id}` or the operator calls `POST /hitl/approvals/{id}/approve`.

### Performance

| Step | Time |
|---|---|
| LLM reasoning (1st call) | ~1,500 ms |
| Tool execution | 100–800 ms |
| LLM synthesis (2nd call) | ~1,500 ms |
| Total end-to-end | 3–5 s |

---

## 6. MCP Server — 13 Tools

The MCP server runs as a stdio subprocess spawned by `custom_agent_service.py`. It is defined in [app/mcp_server/custom_server.py](app/mcp_server/custom_server.py) using `FastMCP`.

### Tool Inventory

#### Cisco Intersight (5 tools)

| Tool | Description | HITL? |
|---|---|---|
| `get_intersight_servers` | List physical servers with status | No |
| `get_intersight_policies` | List server configuration policies | No |
| `get_intersight_alarms` | Get active alarms with severity | No |
| `get_system_summary` | Full infrastructure snapshot | No |
| `create_intersight_server_profile` | Create a new server profile | **Yes** |

#### Cisco ACI / APIC (5 tools)

| Tool | Description | HITL? |
|---|---|---|
| `get_aci_tenants` | List all ACI tenants | No |
| `get_aci_contracts` | List contracts within a tenant | No |
| `get_aci_epgs` | List Endpoint Groups | No |
| `get_aci_health_score` | ACI fabric health score (0–100) | No |
| `create_tenant` | Create a new tenant in ACI | **Yes** |

#### Forecasting (2 tools)

| Tool | Description |
|---|---|
| `forecast_resource_usage` | Predict CPU / memory / health score (2–10 h) |
| `detect_anomaly_mcp` | Z-score anomaly detection on live telemetry |

#### Documentation (1 tool)

| Tool | Description |
|---|---|
| `ask_rag` | Semantic search over Cisco Intersight/ACI documentation |

### HITL Critical Tools

```python
CRITICAL_TOOLS = {"create_tenant", "create_intersight_server_profile"}
```

Any call to these tools is intercepted by `should_continue()` and routed to `hitl_node` before execution.

### Tool Schema Example

```python
@mcp.tool()
async def forecast_resource_usage(
    resource_type: Literal["cpu", "memory", "health_score"],
    horizon_hours: int = 2
) -> str:
    """
    Predict future resource usage using the CTS statistical model.
    Returns JSON with current value, predictions, confidence intervals,
    SLO analysis, and recommendations.
    """
```

---

## 7. Intersight Integration

### Authentication — RSA-SHA256 / ECDSA-SHA256

Intersight uses the HTTP Signatures specification. Each request must carry a cryptographic signature over the request components.

**Signing string format:**
```
(request-target): post /api/v1/telemetry/GroupBys
host: intersight.com
date: Mon, 23 Feb 2026 15:00:00 GMT
digest: SHA-256=<base64(sha256(body))>
```

**Key type detection** (both RSA and EC private keys are supported):

```python
private_key = serialization.load_pem_private_key(pem_bytes, password=None)

if isinstance(private_key, rsa.RSAPrivateKey):
    signature = private_key.sign(signing_string, padding.PKCS1v15(), hashes.SHA256())
    algorithm = "rsa-sha256"
elif isinstance(private_key, ec.EllipticCurvePrivateKey):
    signature = private_key.sign(signing_string, ec.ECDSA(hashes.SHA256()))
    algorithm = "ecdsa-sha256"

auth_header = (
    f'Signature keyId="{API_KEY}",'
    f'algorithm="{algorithm}",'
    f'headers="(request-target) host date digest",'
    f'signature="{base64.b64encode(signature).decode()}"'
)
```

### Telemetry API — Apache Druid

Intersight exposes historical telemetry via a Druid-compatible GroupBy endpoint:

```
POST https://intersight.com/api/v1/telemetry/GroupBys
```

The payload uses Druid query syntax:

```json
{
  "queryType": "groupBy",
  "dataSource": {"type": "table", "name": "PhysicalEntities"},
  "granularity": {"type": "period", "period": "PT5M"},
  "intervals": ["<start>/<end>"],
  "aggregations": [
    {"type": "doubleSum", "name": "cpu_util", "fieldName": "system.cpu.utilization"}
  ]
}
```

### Demo Mode

When `ALLOW_DEMO_MODE=true` and real telemetry is unavailable, `metrics_collector.py` generates synthetic data with sinusoidal pattern + Gaussian noise, allowing full pipeline demonstrations without production credentials.

---

## 8. ACI/APIC Integration

The APIC uses cookie-based session authentication:

```
POST https://<apic>/api/aaaLogin.json
Body: {"aaaUser": {"attributes": {"name": "admin", "pwd": "..."}}}
```

The token is stored in-process and included in subsequent calls as the `APIC-Cookie` header. Each ACI tool function handles token refresh on expiry.

### Example: get_aci_health_score

```python
async def get_aci_health_score() -> str:
    token = await get_apic_token()
    response = await client.get(
        f"{APIC_BASE_URL}/api/node/mo/topology/health.json",
        headers={"APIC-Cookie": token},
        verify=False  # Self-signed cert in lab
    )
    score = response.json()["imdata"][0]["fabricHealthTotal"]["attributes"]["cur"]
    return json.dumps({"health_score": int(score), "status": interpret_score(score)})
```

---

## 9. CTS Forecasting Service

### Architecture

The forecasting pipeline spans three components:

```
MCP Tool (forecast_resource_usage)
  │
  ├── metrics_collector.py  →  Intersight Druid API (or demo data)
  │                             Returns: [65.2, 67.1, ...] (288 points)
  │
  ├── cts_forecaster.py     →  HTTP POST http://cts-service:8004/forecast
  │                             Body: {"history": [...], "horizon": 24}
  │
  └── cts_api_service.py    →  Statistical inference (numpy)
                                Returns: mean + quantiles
```

### Statistical Forecasting Algorithm

The CTS service (`cts-service/cts_api_service.py`) implements a numpy-based statistical model:

```
Input: 288 points (24 h at 5-min resolution)
  │
  ├── Calculate mean and std of history
  ├── Fit linear regression (np.polyfit degree 1) → trend_slope
  ├── Project: predicted[i] = last_value + trend_slope × (i+1) + Gaussian noise
  └── Generate quantile bounds:
        Q10 = predicted - 1.28 × std
        Q50 = predicted
        Q90 = predicted + 1.28 × std

Output: 24 points (2 h at 5-min resolution) with Q10/Q50/Q90
```

**What the model can detect:**
- Linear trends (steadily increasing/decreasing CPU)
- Uncertainty bounds for planning

**What it cannot detect:**
- Cyclical / seasonal patterns
- Multi-variable correlations

**Upgrade path:** Replace `generate_forecast()` in `cts_api_service.py` with Cisco Time Series Model (PyTorch transformer) inference. The API contract (history list → mean + quantiles) remains identical; no changes required in the agent, backend, or frontend.

### SLO Thresholds

```python
SLO_THRESHOLDS = {
    "cpu": 80.0,           # Alert if CPU > 80%
    "memory": 85.0,        # Alert if memory > 85%
    "health_score": 75.0   # Alert if health drops below 75
}
```

Violations trigger warnings in the agent response and increment the Prometheus `cisco_mcp_requests_total{status="error"}` counter.

### Forecast Persistence (SQLite)

Every prediction is persisted in `forecasts.db`:

```sql
-- forecast_runs: one row per invocation
CREATE TABLE forecast_runs (
    id INTEGER PRIMARY KEY,
    resource_type TEXT,          -- 'cpu', 'memory', 'health_score'
    horizon_hours INTEGER,
    current_value REAL,
    predicted_value REAL,
    slo_threshold REAL,
    will_violate BOOLEAN,
    time_to_violation_minutes INTEGER,
    model_version TEXT,
    is_mock BOOLEAN,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    raw_response TEXT,
    forecast_metadata TEXT
);

-- forecast_data: individual time-series points (24 per forecast)
CREATE TABLE forecast_data (
    id INTEGER PRIMARY KEY,
    forecast_run_id INTEGER REFERENCES forecast_runs(id),
    time_offset_minutes INTEGER,
    predicted_value REAL,
    quantile_10 REAL,
    quantile_50 REAL,
    quantile_90 REAL
);
```

Access via REST:
```bash
GET /forecasts/               # List forecasts
GET /forecasts/{id}           # Detail with time series
GET /forecasts/dashboard/stats
GET /forecasts/accuracy/
GET /forecasts/anomalies/recent?hours=24
```

---

## 10. RAG System

The RAG service is an external FastAPI process on port 8001 (`rag_server_grupo40.py`). The MCP tool `ask_rag` proxies to it.

### Pipeline

```
User question
  │
  ▼
HuggingFace all-MiniLM-L6-v2  →  Query embedding (384 dims)
  │
  ▼
ChromaDB similarity search  →  Top-4 chunks from 135 indexed chunks
  │  (5 Intersight markdown docs)
  ▼
GPT-4o-mini  →  Contextual answer grounded in retrieved chunks
```

### Configuration

```python
text_splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
embeddings    = HuggingFaceEmbeddings("sentence-transformers/all-MiniLM-L6-v2")
vectorstore   = Chroma.from_documents(splits, embeddings,
                    collection_name="intersight_docs_grupo40")
retriever     = vectorstore.as_retriever(search_kwargs={"k": 4})
```

### Indexed Documents

| Document | Content |
|---|---|
| `intersight_authentication.md` | API key types, signing process |
| `intersight_api_reference_overview.md` | REST API structure |
| `intersight_overview.md` | Platform concepts |
| `intersight_supported_metrics_overview.md` | Available telemetry metrics |
| `intersight_query_syntax.md` | Druid query syntax |

### Fallback

If the RAG service is unreachable, `ask_rag` returns an error string. No agent crash occurs; the LLM synthesizes a response based on its training data and flags that documentation retrieval failed.

---

## 11. Human-in-the-Loop (HITL)

### Design Principles

1. **Non-blocking**: HITL does not block the event loop. The agent state machine pauses; the HTTP request returns immediately with `hitl_pending: true`.
2. **Targeted**: Only `CRITICAL_TOOLS` trigger HITL. Read operations never require approval.
3. **Session-aware**: An approved session can bypass HITL for the same tool within the session lifetime (avoids re-prompting in multi-turn conversations).
4. **Auditable**: Every decision (approve / reject) increments Prometheus counters and sends a Splunk event.

### Data Model

```python
@dataclass
class ApprovalRequest:
    id: str                     # UUID
    tool_name: str              # e.g. "create_tenant"
    tool_args: dict             # Arguments the agent wants to pass
    session_id: str             # Conversation session
    created_at: datetime
    status: str                 # "pending" | "approved" | "rejected"
    decided_at: Optional[datetime]
    decision_by: Optional[str]
```

### API Endpoints

```
GET  /hitl/approvals            # List pending approvals
GET  /hitl/approvals/{id}       # Get single approval
POST /hitl/approvals/{id}/approve   # Approve (runs the tool)
POST /hitl/approvals/{id}/reject    # Reject (tool is not executed)
GET  /hitl/stats                # Aggregate counts
```

### Approve Flow

```
POST /hitl/approvals/{id}/approve
  │
  ├── HITLManager.get_request(id)
  ├── Mark status = "approved"
  ├── Store bypass: session_id → tool_name
  ├── hitl_decisions_total{decision="approved"}.inc()  [Prometheus]
  ├── hitl_pending_gauge.dec()                          [Prometheus]
  ├── asyncio.create_task(splunk.send_event("hitl_decision", {...}))
  └── Return {"status": "approved", "tool_name": ..., "tool_args": ...}

Frontend receives the approved args and re-submits the original question.
The agent's session bypass allows it to proceed directly to tool execution.
```

---

## 12. Observability Stack

The observability layer has three independent outputs, all fire-and-forget to avoid blocking the agent.

### 12.1 Prometheus Metrics

Defined in [app/services/observability.py](app/services/observability.py):

#### Agent-level metrics

| Metric | Type | Labels | Description |
|---|---|---|---|
| `cisco_mcp_requests_total` | Counter | `status` (success/error) | Total agent invocations |
| `cisco_mcp_request_duration_seconds` | Histogram | — | E2E agent latency |
| `cisco_mcp_tools_used_total` | Counter | `tool` | Per-tool call count |
| `cisco_mcp_hitl_pending` | Gauge | — | HITL approvals in queue |
| `cisco_mcp_hitl_decisions_total` | Counter | `decision` (approved/rejected) | HITL outcomes |

#### HTTP-level metrics (middleware)

| Metric | Type | Labels | Description |
|---|---|---|---|
| `http_requests_total` | Counter | `method`, `path`, `status` | HTTP requests by endpoint |
| `http_request_duration_seconds` | Histogram | `method`, `path` | HTTP latency |

#### Instrumentation points

```
custom_agent_service.ask():
  - start = time.perf_counter()
  - [agent runs...]
  - agent_requests_total.labels("success").inc()
  - agent_request_duration.observe(elapsed)
  - for tool in tools_used: tools_used_total.labels(tool=tool).inc()
  - asyncio.create_task(splunk.send_event(...))

hitl_router.approve_action():
  - hitl_decisions_total.labels("approved").inc()
  - hitl_pending_gauge.dec()

hitl_router.reject_action():
  - hitl_decisions_total.labels("rejected").inc()
  - hitl_pending_gauge.dec()
```

#### Metrics endpoint

```python
# app/main.py
@app.get("/metrics", include_in_schema=False)
async def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)
```

```bash
curl http://localhost:8002/metrics | grep cisco_mcp
# cisco_mcp_requests_total{status="success"} 42.0
# cisco_mcp_request_duration_seconds_sum 185.3
# cisco_mcp_tools_used_total{tool="get_intersight_alarms"} 15.0
```

### 12.2 ObservabilityMiddleware

Defined in [app/middleware/observability.py](app/middleware/observability.py):

```python
class ObservabilityMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        if request.url.path == "/metrics":
            return await call_next(request)   # Don't instrument itself

        start = time.time()
        response = await call_next(request)
        duration = time.time() - start

        # Normalize dynamic path segments (UUIDs, numeric IDs)
        path = normalize_path(request.url.path)

        http_requests_total.labels(
            request.method, path, response.status_code
        ).inc()
        http_request_duration.labels(request.method, path).observe(duration)

        return response
```

Path normalization: `/hitl/approvals/550e8400-e29b-...` → `/hitl/approvals/{id}`

### 12.3 Prometheus Scrape Configuration

File: [prometheus/prometheus.yml](prometheus/prometheus.yml)

```yaml
global:
  scrape_interval: 15s
  evaluation_interval: 15s

scrape_configs:
  - job_name: "cisco-mcp-agent"
    static_configs:
      - targets: ["custom-agent-backend:8000"]
    metrics_path: "/metrics"
```

Retention: 15 days (`--storage.tsdb.retention.time=15d`)

### 12.4 Grafana Dashboard

Auto-provisioned via [grafana/provisioning/](grafana/provisioning/).

**Datasource** ([prometheus.yml](grafana/provisioning/datasources/prometheus.yml)):
```yaml
datasources:
  - name: Prometheus
    type: prometheus
    url: http://prometheus:9090
    isDefault: true
```

**Dashboard** ([cisco-mcp-agent.json](grafana/dashboards/cisco-mcp-agent.json)) — 7 panels:

| Section | Panel | Query |
|---|---|---|
| Agent Overview | Total Successful Requests | `cisco_mcp_requests_total{status="success"}` |
| Agent Overview | Total Errors | `cisco_mcp_requests_total{status="error"}` |
| Agent Overview | P95 Latency | `histogram_quantile(0.95, rate(cisco_mcp_request_duration_seconds_bucket[5m]))` |
| Agent Overview | HITL Pending | `cisco_mcp_hitl_pending` |
| Agent Overview | HITL Decisions | `cisco_mcp_hitl_decisions_total` |
| Latency | Percentiles (P50/P95/P99) | `histogram_quantile(0.X, rate(...[5m]))` |
| Latency | Request Rate | `rate(cisco_mcp_requests_total[1m])` |
| Tool Usage | Top 10 Tools | `topk(10, cisco_mcp_tools_used_total)` |
| Tool Usage | Tool Call Rate | `rate(cisco_mcp_tools_used_total[5m])` |
| HTTP Layer | Request Rate by Endpoint | `rate(http_requests_total[1m])` |
| HTTP Layer | P95 by Endpoint | `histogram_quantile(0.95, rate(http_request_duration_seconds_bucket[5m]))` |

Access: http://localhost:3000 (anonymous admin, no login required)

### 12.5 Splunk HEC Integration

`SplunkHECClient` in [app/services/observability.py](app/services/observability.py):

```python
class SplunkHECClient:
    def __init__(self):
        self.url   = os.getenv("SPLUNK_HEC_URL")
        self.token = os.getenv("SPLUNK_HEC_TOKEN")
        self.index  = os.getenv("SPLUNK_INDEX", "main")
        self.source = os.getenv("SPLUNK_SOURCE", "cisco-mcp-agent")
        self.enabled = (
            bool(self.url and self.token)
            and os.getenv("SPLUNK_ENABLED", "true").lower() == "true"
        )

    def send_event(self, event_type: str, data: dict) -> None:
        if not self.enabled:
            return
        asyncio.create_task(self._post(event_type, data))

    async def _post(self, event_type: str, data: dict):
        payload = {
            "event": {"event_type": event_type, **data},
            "index": self.index,
            "source": self.source,
            "sourcetype": "_json"
        }
        async with httpx.AsyncClient(verify=False, follow_redirects=False) as client:
            resp = await client.post(
                self.url,
                headers={"Authorization": f"Splunk {self.token}"},
                json=payload,
                timeout=5.0
            )
            if resp.status_code not in (200, 201):
                logger.warning(f"Splunk HEC non-200: {resp.status_code}")
```

#### Event Types

| Event Type | Trigger | Key Fields |
|---|---|---|
| `agent_request` | Every `ask()` completion | `question`, `tools_used`, `duration_ms`, `session_id`, `status` |
| `agent_error` | `ask()` exception | `error`, `question`, `duration_ms` |
| `hitl_decision` | Approve or reject | `decision`, `tool_name`, `approval_id`, `session_id` |

#### Splunk SPL Queries

```spl
-- All events
index=amer_intersight source=cisco-mcp-agent | table _time event_type status duration_ms

-- Average latency by hour
index=amer_intersight source=cisco-mcp-agent event_type=agent_request
| timechart span=1h avg(duration_ms) as avg_ms

-- Tool usage frequency
index=amer_intersight source=cisco-mcp-agent event_type=agent_request
| mvexpand tools_used | top 10 tools_used

-- Error rate
index=amer_intersight source=cisco-mcp-agent
| timechart span=5m count(eval(status="error")) as errors count as total
```

---

## 13. Data Persistence

### Database: `forecasts.db` (SQLite)

Managed by SQLAlchemy. Initialized at startup via `init_db()`.

Tables:
- `forecast_runs` — one row per forecasting invocation
- `forecast_data` — individual quantile data points per forecast
- `anomaly_detection_runs` — anomaly detection invocations
- `anomaly_data` — individual anomaly data points

### Accessing History

```bash
# Via REST API
curl http://localhost:8002/forecasts/?resource_type=cpu&limit=10

# Direct SQLite
docker exec -it custom-agent-backend sqlite3 /app/forecast.db \
  "SELECT id, resource_type, predicted_value, will_violate, timestamp
   FROM forecast_runs ORDER BY timestamp DESC LIMIT 10;"
```

---

## 14. Frontend (React + TypeScript)

### Components

| File | Purpose |
|---|---|
| [frontend/src/App.tsx](frontend/src/App.tsx) | Root — tab routing between Chat and Forecast Dashboard |
| [frontend/src/components/Chat.tsx](frontend/src/components/Chat.tsx) | Main chat interface with HITL approval UI |
| [frontend/src/components/Header.tsx](frontend/src/components/Header.tsx) | Cisco-branded navigation |
| [frontend/src/config/appConfig.ts](frontend/src/config/appConfig.ts) | Backend URL and feature flags |
| [frontend/src/types/chat.ts](frontend/src/types/chat.ts) | TypeScript interfaces for messages |
| [frontend/src/styles/index.css](frontend/src/styles/index.css) | TailwindCSS base |

### Chat Request Flow

```typescript
const response = await fetch(`${APP_CONFIG.CUSTOM_BACKEND_URL}/custom/ask`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ question: input, thread_id: threadId, session_id: sessionId })
});
const data = await response.json();
// data.answer — markdown string
// data.tools_used — list of tool names shown as badges
// data.hitl_pending — boolean: show approval UI
// data.approval_id — UUID for HITL endpoints
```

### HITL UI Flow

When `hitl_pending = true`, Chat.tsx renders an approval panel:
- Displays tool name and args
- "Approve" button → `POST /hitl/approvals/{id}/approve`
- "Reject" button → `POST /hitl/approvals/{id}/reject`
- On approve, re-submits the original question so the agent continues

### Forecast Dashboard

A dedicated tab uses `recharts.AreaChart` to display:
- P10–P90 quantile bands (shaded area)
- P50 median line
- Current value marker
- SLO threshold line (dashed red)

Data source: `GET /forecasts/{id}` (latest forecast for selected resource type)

---

## 15. Authentication & Security

### Intersight (RSA/ECDSA)

- API key ID stored in `INTERSIGHT_API_KEY` (3-part key ID separated by `/`)
- Private key PEM stored in `INTERSIGHT_SECRET_KEY`
- Auto-detects RSA vs EC key type
- Signs every request — no session tokens

### ACI/APIC (Basic Auth → Session Token)

- Username/password → APIC login endpoint
- Session token stored in memory, refreshed on 401

### Credentials Management

- All secrets in `.env` file, never committed to source control (`.gitignore` excludes it)
- Docker Compose reads from `.env` at runtime
- Production recommendation: replace `.env` with Docker Secrets or Vault

### CORS

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3001"],
    allow_methods=["*"],
    allow_headers=["*"],
)
```

---

## 16. Docker Compose Deployment

### Services

```yaml
services:
  cts-service:           # Port 8004 — statistical forecasting
  custom-agent-backend:  # Port 8002 — FastAPI + LangGraph agent
  prometheus:            # Port 9090 — metrics collection
  grafana:               # Port 3000 — dashboards
```

### Quick Start

```bash
# 1. Copy and edit credentials
cp .env.example .env      # Fill OPENAI_API_KEY, INTERSIGHT_*, APIC_*

# 2. Start all services
docker-compose up -d

# 3. Verify all containers are healthy
docker-compose ps

# 4. Start frontend (dev)
cd frontend && npm install && npm run dev

# 5. Access the stack
# App: http://localhost:5173
# API docs: http://localhost:8002/docs
# Metrics: http://localhost:8002/metrics
# Prometheus: http://localhost:9090
# Grafana: http://localhost:3000
```

### Rebuild after code changes

```bash
docker-compose up -d --build
```

### Logs

```bash
docker logs custom-agent-backend -f   # Agent logs
docker logs cts-service -f            # Forecast service logs
docker logs prometheus -f             # Prometheus logs
```

---

## 17. API Endpoints Reference

### Agent

| Method | Path | Description |
|---|---|---|
| POST | `/custom/ask` | Submit a question to the agent |
| GET | `/custom/health` | Agent health check |

**POST /custom/ask**
```json
// Request
{
  "question": "¿Cuántas alarmas críticas hay en Intersight?",
  "thread_id": "thread-abc123",
  "session_id": "session-xyz"
}

// Response
{
  "answer": "Hay 3 alarmas críticas...",
  "tools_used": ["get_intersight_alarms"],
  "hitl_pending": false,
  "approval_id": null
}
```

### HITL

| Method | Path | Description |
|---|---|---|
| GET | `/hitl/approvals` | List pending approvals |
| GET | `/hitl/approvals/{id}` | Get approval detail |
| POST | `/hitl/approvals/{id}/approve` | Approve and unblock tool |
| POST | `/hitl/approvals/{id}/reject` | Reject tool execution |
| GET | `/hitl/stats` | Aggregate HITL statistics |

### Forecasts

| Method | Path | Description |
|---|---|---|
| GET | `/forecasts/` | List forecasts (filter: `resource_type`, `limit`) |
| GET | `/forecasts/{id}` | Forecast detail with time series |
| GET | `/forecasts/dashboard/stats` | Aggregate statistics |
| GET | `/forecasts/accuracy/` | Accuracy metrics |
| GET | `/forecasts/anomalies/recent` | Recent anomalies (`?hours=24`) |

### Observability

| Method | Path | Description |
|---|---|---|
| GET | `/metrics` | Prometheus text format |
| GET | `/health` | Backend health |

---

## 18. Environment Variables

### Required

| Variable | Description |
|---|---|
| `OPENAI_API_KEY` | OpenAI API key for GPT-4o-mini |
| `INTERSIGHT_API_KEY` | Intersight API key ID (3-part) |
| `INTERSIGHT_SECRET_KEY` | RSA or EC private key PEM |
| `INTERSIGHT_BASE_URL` | `https://intersight.com` |
| `APIC_BASE_URL` | APIC URL, e.g. `https://10.96.253.245` |
| `APIC_USERNAME` | APIC username |
| `APIC_PASSWORD` | APIC password |

### Optional — LangSmith

| Variable | Default | Description |
|---|---|---|
| `LANGCHAIN_API_KEY` | — | LangSmith API key |
| `LANGCHAIN_TRACING_V2` | `false` | Enable LangSmith tracing |
| `LANGCHAIN_PROJECT` | `Cisco_MCP_Agent_App` | LangSmith project name |

### Optional — Application

| Variable | Default | Description |
|---|---|---|
| `ALLOW_DEMO_MODE` | `true` | Synthetic data fallback |
| `MCP_SERVER_PATH` | `/app/mcp_server/custom_server.py` | MCP server script |
| `CTS_SERVICE_URL` | `http://cts-service:8004` | Forecasting service URL |
| `RAG_SERVER_URL` | `http://host.docker.internal:8001` | RAG service URL |
| `LLM_PROVIDER` | `openai` | LLM provider |

### Optional — Splunk HEC

| Variable | Default | Description |
|---|---|---|
| `SPLUNK_HEC_URL` | — | Full HEC URL including `/services/collector` |
| `SPLUNK_HEC_TOKEN` | — | HEC token (UUID) |
| `SPLUNK_INDEX` | `main` | Splunk index name |
| `SPLUNK_SOURCE` | `cisco-mcp-agent` | Event source identifier |
| `SPLUNK_ENABLED` | `true` | Set `false` to disable entirely |

> If `SPLUNK_HEC_URL` or `SPLUNK_HEC_TOKEN` are absent, Splunk integration is silently disabled. The agent starts normally.

---

## 19. Validation & Testing

### Test Suite

```bash
cd Cisco_MCP_Agent_APP
docker-compose up -d

pytest tests/test_validation_metrics.py -v
```

### Test Categories

| Category | Tests | Metric |
|---|---|---|
| Tool selection | 8 queries across 4 categories | 87–95% accuracy |
| RAG quality | 5 documentation queries with keyword validation | 80%+ pass rate |
| Forecasting | CTS service availability + quantile validation | ~100 ms inference |
| Latency | E2E response time for 4 query types | P50 ~3.2 s, P95 ~6.5 s |

### Verification Checklist

After deployment, verify the full stack:

```bash
# 1. Agent responds
curl -s -X POST http://localhost:8002/custom/ask \
  -H "Content-Type: application/json" \
  -d '{"question":"system status","thread_id":"test"}' | jq .answer

# 2. Prometheus metrics populate
curl -s http://localhost:8002/metrics | grep cisco_mcp

# 3. Prometheus scrapes successfully
curl -s http://localhost:9090/api/v1/targets | jq '.data.activeTargets[0].health'
# Expected: "up"

# 4. Grafana loads dashboard
open http://localhost:3000  # No login required

# 5. Splunk receives events (requires Splunk HEC configured)
# Login to Splunk → Search: index=amer_intersight source=cisco-mcp-agent

# 6. HITL works end-to-end
curl -X POST http://localhost:8002/custom/ask \
  -H "Content-Type: application/json" \
  -d '{"question":"crea el tenant Demo","thread_id":"t1","session_id":"s1"}'
# Response should include hitl_pending=true and approval_id

# Approve it
APPROVAL_ID="<id from above>"
curl -X POST http://localhost:8002/hitl/approvals/$APPROVAL_ID/approve

# 7. Forecast persists
curl http://localhost:8002/forecasts/dashboard/stats
```

---

## Project Structure

```
Cisco_MCP_Agent_APP/
├── app/                               # Backend (FastAPI + LangGraph + MCP)
│   ├── main.py                        # Entry point: routes, middleware, /metrics
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── middleware/
│   │   └── observability.py           # HTTP instrumentation middleware
│   ├── routers/
│   │   ├── custom_agent_router.py     # /custom/ask, /custom/health
│   │   ├── forecast_router.py         # /forecasts/*
│   │   └── hitl_router.py             # /hitl/approvals/*
│   ├── services/
│   │   ├── custom_agent_service.py    # Agent singleton + LangGraph graph
│   │   ├── observability.py           # Prometheus metrics + Splunk HEC client
│   │   ├── cts_forecaster.py          # HTTP client to CTS service
│   │   ├── forecast_persistence.py    # SQLAlchemy CRUD for forecasts
│   │   └── metrics_collector.py       # Intersight/ACI telemetry fetcher
│   ├── flows/
│   │   ├── custom_agent.py            # LangGraph graph definition
│   │   └── hitl_manager.py            # HITLManager singleton
│   ├── models/
│   │   ├── forecast_models.py         # ForecastRun, ForecastData ORM
│   │   └── hitl_models.py             # ApprovalRequest dataclass
│   ├── schemas/
│   │   └── custom_agent_schema.py     # Pydantic models
│   └── mcp_server/
│       ├── custom_server.py           # 13 MCP tools (FastMCP)
│       └── config.py                  # Subprocess launch config
├── cts-service/                       # Time-series forecasting microservice
│   ├── cts_api_service.py             # FastAPI: /forecast, /anomaly, /health
│   └── Dockerfile
├── frontend/                          # React + TypeScript chat UI
│   └── src/
│       ├── App.tsx                    # Tab router (Chat | Forecast Dashboard)
│       ├── components/
│       │   ├── Chat.tsx               # Chat + HITL approval panel
│       │   └── Header.tsx             # Cisco-branded nav
│       ├── config/appConfig.ts
│       └── types/chat.ts
├── prometheus/
│   └── prometheus.yml                 # Scrape config (15 s interval)
├── grafana/
│   ├── provisioning/
│   │   ├── datasources/prometheus.yml
│   │   └── dashboards/dashboard.yml
│   └── dashboards/
│       └── cisco-mcp-agent.json       # 7-panel Grafana dashboard
├── tests/
│   └── test_validation_metrics.py     # Validation test suite
├── docker-compose.yml                 # 4-service orchestration
├── .env                               # Credentials (not committed)
├── CLAUDE.md                          # Claude Code project instructions
└── TECHNICAL_DOCUMENTATION.md        # This document
```

---

*Cisco MCP Agent — Technical Documentation v2.0 — February 2026*
