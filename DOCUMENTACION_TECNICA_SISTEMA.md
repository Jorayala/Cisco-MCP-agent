# 📘 Documentación Técnica: Cisco MCP Agent APP

**Sistema de Gestión Inteligente de Infraestructura Cisco con Capacidades Predictivas**

---

## 📑 Tabla de Contenidos

1. [Visión General del Sistema](#1-visión-general-del-sistema)
2. [Arquitectura Completa](#2-arquitectura-completa)
3. [Componentes del Sistema](#3-componentes-del-sistema)
4. [Sistema de Predicción con CTS Model](#4-sistema-de-predicción-con-cts-model)
5. [Flujos de Ejecución Detallados](#5-flujos-de-ejecución-detallados)
6. [APIs y Endpoints](#6-apis-y-endpoints)
7. [Base de Datos y Persistencia](#7-base-de-datos-y-persistencia)
8. [Despliegue y Configuración](#8-despliegue-y-configuración)

---

# 1. Visión General del Sistema

## 🎯 Propósito

**Cisco MCP Agent APP** es un agente conversacional inteligente que permite:

1. **Gestionar infraestructura Cisco** (Intersight/ACI) mediante lenguaje natural
2. **Predecir comportamiento futuro** de recursos (CPU, memoria, health scores)
3. **Detectar anomalías** en tiempo real
4. **Consultar documentación** técnica contextual
5. **Persistir y analizar** histórico de predicciones

## 🏆 Características Principales

| Característica | Descripción | Tecnología |
|----------------|-------------|------------|
| **Conversacional** | Interfaz en lenguaje natural | GPT-4o-mini |
| **Predictiva** | Forecasting 2-10 horas | Cisco Time Series Model |
| **Multi-herramienta** | 13 herramientas integradas | MCP (Model Context Protocol) |
| **Arquitectura ReAct** | Razonamiento + Acción cíclica | LangGraph |
| **Persistencia** | Tracking de predicciones | SQLAlchemy + SQLite |
| **Observabilidad** | Tracing completo | LangSmith |

---

# 2. Arquitectura Completa

## 🏗️ Diagrama de Arquitectura

```
┌────────────────────────────────────────────────────────────────────┐
│                         USUARIO (Browser)                          │
└─────────────────────────────┬──────────────────────────────────────┘
                              │ HTTPS
                              ▼
┌────────────────────────────────────────────────────────────────────┐
│  FRONTEND (Port 3001)                                              │
│  ┌──────────────────────────────────────────────────────────────┐ │
│  │  React 18 + TypeScript + Vite                                │ │
│  │  • Chat Interface (mensajes user/assistant)                  │ │
│  │  • Markdown rendering                                        │ │
│  │  • Real-time updates                                         │ │
│  └──────────────────────────────────────────────────────────────┘ │
└─────────────────────────────┬──────────────────────────────────────┘
                              │ HTTP POST /custom/ask
                              ▼
┌────────────────────────────────────────────────────────────────────┐
│  BACKEND (Port 8001)                                               │
│  ┌──────────────────────────────────────────────────────────────┐ │
│  │  FASTAPI APPLICATION                                         │ │
│  │  ┌────────────┐    ┌───────────────┐    ┌────────────────┐ │ │
│  │  │  Router    │───▶│  Service      │───▶│  LangGraph     │ │ │
│  │  │  Layer     │    │  Layer        │    │  Agent         │ │ │
│  │  └────────────┘    └───────────────┘    └────────┬───────┘ │ │
│  └──────────────────────────────────────────────────┼─────────┘ │
│                                                       │            │
│  ┌────────────────────────────────────────────────────────────┐  │
│  │  LANGGRAPH REACT AGENT                                     │  │
│  │                                                             │  │
│  │  ┌──────────┐     ┌─────────────────────────────────┐     │  │
│  │  │  START   │────▶│    LLM NODE (GPT-4o-mini)       │     │  │
│  │  └──────────┘     │  • System Prompt                │     │  │
│  │                   │  • Tool selection               │     │  │
│  │                   │  • Reasoning                    │     │  │
│  │                   └────────────┬────────────────────┘     │  │
│  │                                │                           │  │
│  │                   ┌────────────▼────────────────────┐     │  │
│  │                   │  CONDITIONAL EDGE               │     │  │
│  │                   │  ¿Tool calls?                  │     │  │
│  │                   └─────┬──────────────────┬────────┘     │  │
│  │                         │ YES              │ NO           │  │
│  │                         ▼                  ▼              │  │
│  │                  ┌────────────┐         ┌─────┐          │  │
│  │                  │ TOOLS NODE │         │ END │          │  │
│  │                  │ Execute    │         └─────┘          │  │
│  │                  │ MCP tools  │                          │  │
│  │                  └─────┬──────┘                          │  │
│  │                        │                                  │  │
│  │                        └────────┐                        │  │
│  │                                 ▼                        │  │
│  │                          Back to LLM                     │  │
│  └─────────────────────────────────────────────────────────┘  │
│                                                                 │
│  ┌─────────────────────────────────────────────────────────┐  │
│  │  MCP SERVER - 13 TOOLS                                  │  │
│  │  ┌───────────────────────────────────────────────────┐  │  │
│  │  │  INTERSIGHT (5 tools):                            │  │  │
│  │  │  • get_intersight_servers()                       │  │  │
│  │  │  • get_intersight_policies()                      │  │  │
│  │  │  • get_intersight_alarms()                        │  │  │
│  │  │  • create_intersight_server_profile()             │  │  │
│  │  │  • get_system_summary()                           │  │  │
│  │  │                                                    │  │  │
│  │  │  ACI (5 tools):                                   │  │  │
│  │  │  • get_aci_tenants()                              │  │  │
│  │  │  • get_aci_contracts()                            │  │  │
│  │  │  • get_aci_epgs()                                 │  │  │
│  │  │  • get_aci_health_score()                         │  │  │
│  │  │  • create_tenant()                                │  │  │
│  │  │                                                    │  │  │
│  │  │  FORECASTING (2 tools):                           │  │  │
│  │  │  • forecast_resource_usage() ◀──────┐            │  │  │
│  │  │  • detect_anomaly_mcp()              │            │  │  │
│  │  │                                       │            │  │  │
│  │  │  DOCUMENTATION (1 tool):             │            │  │  │
│  │  │  • ask_rag()                          │            │  │  │
│  │  └────────────────────────────────────┼─┼────────────┘  │  │
│  └─────────────────────────────────────────┼────────────────┘  │
│                                             │                   │
│  ┌──────────────────────────────────────────┼─────────────────┐│
│  │  SERVICES LAYER                          │                 ││
│  │  ┌────────────────────────────────────┐  │                 ││
│  │  │  metrics_collector.py              │  │                 ││
│  │  │  • get_intersight_cpu_history() ◀──┼──┘                 ││
│  │  │  • get_intersight_memory_history() │                    ││
│  │  │  • get_aci_health_history()        │                    ││
│  │  │  • RSA-SHA256 Auth                 │                    ││
│  │  │  • Apache Druid queries            │                    ││
│  │  └──────────────────┬─────────────────┘                    ││
│  │                     │                                       ││
│  │  ┌──────────────────▼─────────────────┐                    ││
│  │  │  cts_forecaster.py                 │                    ││
│  │  │  • get_forecaster()                │                    ││
│  │  │  • Selector: Real vs Mock         │                    ││
│  │  └──────────────────┬─────────────────┘                    ││
│  │                     │                                       ││
│  │  ┌──────────────────▼─────────────────┐                    ││
│  │  │  forecast_persistence.py           │                    ││
│  │  │  • save_forecast()                 │                    ││
│  │  │  • get_forecast_runs()             │                    ││
│  │  │  • calculate_accuracy()            │                    ││
│  │  └────────────────────────────────────┘                    ││
│  └────────────────────────────────────────────────────────────┘│
│                                                                 │
│  ┌─────────────────────────────────────────────────────────┐  │
│  │  DATABASE (SQLite)                                      │  │
│  │  • forecast_runs (predicciones completas)              │  │
│  │  • forecast_predictions (valores individuales)         │  │
│  │  • anomaly_detection_runs                              │  │
│  │  • detected_anomalies                                  │  │
│  └─────────────────────────────────────────────────────────┘  │
└─────────────────────────────┬──────────────────────────────────┘
                              │ HTTP (Docker network)
                              ▼
┌────────────────────────────────────────────────────────────────────┐
│  CTS MODEL SERVICE (Port 8004) - Python 3.11                      │
│  ┌──────────────────────────────────────────────────────────────┐ │
│  │  Cisco Time Series Model (cisco-ai/cisco-tsm-1.0)           │ │
│  │  ┌────────────────────────────────────────────────────────┐ │ │
│  │  │  FastAPI Endpoints:                                    │ │ │
│  │  │  • POST /forecast                                      │ │ │
│  │  │    Input: {"time_series": [...], "horizon": 120}      │ │ │
│  │  │    Output: {"mean": [...], "quantiles": {...}}        │ │ │
│  │  │                                                         │ │ │
│  │  │  • POST /anomaly                                       │ │ │
│  │  │    Input: {"time_series": [...]}                      │ │ │
│  │  │    Output: {"anomalies": [...], "scores": [...]}      │ │ │
│  │  └────────────────────────────────────────────────────────┘ │ │
│  │                                                              │ │
│  │  ┌────────────────────────────────────────────────────────┐ │ │
│  │  │  CiscoTsmMR Model (PyTorch)                            │ │ │
│  │  │  • 50-layer Transformer                                │ │ │
│  │  │  • Multiresolution architecture                        │ │ │
│  │  │  • Pre-trained on 300B+ data points                    │ │ │
│  │  │  • Zero-shot forecasting                               │ │ │
│  │  └────────────────────────────────────────────────────────┘ │ │
│  └──────────────────────────────────────────────────────────────┘ │
└────────────────────────────────────────────────────────────────────┘
```

---

# 3. Componentes del Sistema

## 3.1 Frontend (React + TypeScript)

### Archivo: `frontend/src/components/Chat.tsx`

```typescript
import { useState } from 'react';
import { APP_CONFIG } from '../config/appConfig';

export function Chat() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [threadId] = useState(() => 
    `thread-${Date.now()}-${Math.random().toString(36).substr(2, 9)}`
  );

  const sendMessage = async () => {
    if (!input.trim() || loading) return;

    // Add user message
    const userMessage: Message = {
      id: Date.now().toString(),
      role: 'user',
      content: input,
      timestamp: new Date()
    };
    
    setMessages(prev => [...prev, userMessage]);
    setInput('');
    setLoading(true);

    try {
      // Call backend agent
      const response = await fetch(
        `${APP_CONFIG.CUSTOM_BACKEND_URL}/custom/ask`,
        {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            question: input,
            thread_id: threadId
          })
        }
      );

      const data = await response.json();

      // Add agent response
      const agentMessage: Message = {
        id: (Date.now() + 1).toString(),
        role: 'assistant',
        content: data.answer,
        timestamp: new Date(),
        tools_used: data.tools_used
      };

      setMessages(prev => [...prev, agentMessage]);

    } catch (error) {
      console.error('Error:', error);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="flex flex-col h-screen">
      <div className="flex-1 overflow-y-auto p-4">
        {messages.map(msg => (
          <MessageComponent key={msg.id} message={msg} />
        ))}
      </div>
      
      <div className="border-t p-4">
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyPress={(e) => e.key === 'Enter' && sendMessage()}
          placeholder="Pregunta sobre tu infraestructura..."
        />
        <button onClick={sendMessage} disabled={loading}>
          Enviar
        </button>
      </div>
    </div>
  );
}
```

**Conceptos clave:**
- `threadId`: Mantiene contexto de conversación
- Estado local con `useState`
- Comunicación asíncrona con backend
- UI reactiva con loading states

---

## 3.2 Backend (FastAPI)

### Archivo: `app/main.py`

```python
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routers import custom_agent_router, forecast_router
from services.forecast_persistence import init_db
import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# Create FastAPI application
app = FastAPI(
    title="Cisco MCP Agent Backend",
    description="ReAct agent with forecasting capabilities",
    version="2.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3001"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(custom_agent_router.router)
app.include_router(forecast_router.router, prefix="/forecasts")

@app.on_event("startup")
async def startup_event():
    """Initialize database on startup."""
    logger.info("🚀 Initializing backend...")
    init_db()  # Create database tables
    logger.info("✅ Backend ready")

@app.get("/health")
async def health():
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
```

---

## 3.3 Agente LangGraph

### Archivo: `app/services/custom_agent_service.py`

```python
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode
from langchain_openai import ChatOpenAI
from typing import TypedDict, Sequence
from langchain_core.messages import BaseMessage, HumanMessage
import operator

# ============================================================================
# STATE DEFINITION
# ============================================================================

class AgentState(TypedDict):
    """
    State shared across all nodes in the graph.
    
    The state accumulates information as the agent executes:
    - messages: Full conversation history
    - tools_used: List of tools called during execution
    """
    messages: Annotated[Sequence[BaseMessage], operator.add]
    tools_used: list[str]

# ============================================================================
# SYSTEM PROMPT
# ============================================================================

SYSTEM_PROMPT = """
Eres un asistente experto en infraestructura Cisco (Intersight y ACI) con 
capacidades predictivas avanzadas.

HERRAMIENTAS DISPONIBLES (13 tools):

1. INTERSIGHT - Gestión de Servidores (5 tools):
   - get_intersight_servers(filter): Lista servidores físicos
   - get_intersight_policies(): Ver server policies
   - get_intersight_alarms(): Alarmas activas
   - create_intersight_server_profile(): Crear profile
   - get_system_summary(): Resumen general

2. ACI - Networking (5 tools):
   - get_aci_tenants(): Lista tenants
   - get_aci_contracts(): Ver contracts
   - get_aci_epgs(): Ver EPGs
   - get_aci_health_score(): Health score del fabric
   - create_tenant(): Crear nuevo tenant

3. FORECASTING - Predicción (2 tools):
   - forecast_resource_usage(resource_type, horizon_hours): 
     Predice CPU/Memory/Health futuro usando Cisco Time Series Model
   - detect_anomaly_mcp(resource_type): 
     Detecta comportamientos anómalos en métricas

4. DOCUMENTATION - RAG (1 tool):
   - ask_rag(query): Consulta documentación técnica

REGLAS DE USO:

1. Para ESTADOS ACTUALES → usa herramientas get_*
   Ejemplo: "¿Cuántos servidores hay?" → get_intersight_servers

2. Para PREDICCIONES FUTURAS → usa forecast_resource_usage
   Ejemplo: "¿El CPU subirá?" → forecast_resource_usage

3. Para ANOMALÍAS → usa detect_anomaly_mcp
   Ejemplo: "¿Hay algo raro?" → detect_anomaly_mcp

4. Para DOCUMENTACIÓN → usa ask_rag
   Ejemplo: "¿Cómo funciona X?" → ask_rag

Responde siempre en español, de forma clara y profesional.
"""

# ============================================================================
# AGENT SERVICE
# ============================================================================

class CustomAgentService:
    def __init__(self):
        self.llm = None
        self.graph = None
        self.tools = []
        
    def initialize(self):
        """Initialize LLM and build LangGraph."""
        
        # 1. Initialize LLM (GPT-4o-mini)
        self.llm = ChatOpenAI(
            model="gpt-4o-mini",
            temperature=0.7
        )
        
        # 2. Load MCP tools (13 tools from MCP server)
        self.tools = self._load_mcp_tools()
        
        # 3. Bind tools to LLM
        llm_with_tools = self.llm.bind_tools(self.tools)
        
        # 4. Build graph
        self.graph = self._build_graph(llm_with_tools)
    
    def _build_graph(self, llm_with_tools):
        """
        Build the ReAct agent graph.
        
        Graph structure:
        START → llm → [conditional] → tools → llm → END
                           ↓ (no tool calls)
                          END
        """
        
        workflow = StateGraph(AgentState)
        
        # Add nodes
        workflow.add_node("llm", self._llm_node(llm_with_tools))
        workflow.add_node("tools", ToolNode(self.tools))
        
        # Set entry point
        workflow.set_entry_point("llm")
        
        # Add conditional edge from llm
        workflow.add_conditional_edges(
            "llm",
            self._should_continue,
            {
                "continue": "tools",  # If tool calls → execute tools
                "end": END            # If no tool calls → end
            }
        )
        
        # Add edge from tools back to llm
        workflow.add_edge("tools", "llm")
        
        return workflow.compile()
    
    def _llm_node(self, llm):
        """Node that calls the LLM."""
        def node_function(state: AgentState):
            messages = state["messages"]
            
            # Prepend system prompt if first message
            if len(messages) == 1:
                messages = [
                    {"role": "system", "content": SYSTEM_PROMPT}
                ] + messages
            
            # Call LLM
            response = llm.invoke(messages)
            
            # Track tools used
            tools_used = state.get("tools_used", [])
            if hasattr(response, 'tool_calls') and response.tool_calls:
                for tc in response.tool_calls:
                    tools_used.append(tc['name'])
            
            return {
                "messages": [response],
                "tools_used": tools_used
            }
        
        return node_function
    
    def _should_continue(self, state: AgentState):
        """
        Conditional edge function.
        
        Decides if execution should:
        - Continue to tools node (if LLM made tool calls)
        - End (if LLM generated final answer)
        """
        messages = state["messages"]
        last_message = messages[-1]
        
        if hasattr(last_message, 'tool_calls') and last_message.tool_calls:
            return "continue"  # Execute tools
        
        return "end"  # Finish execution
    
    async def ask(self, question: str, thread_id: str):
        """
        Execute agent with a question.
        
        Args:
            question: User's question
            thread_id: Conversation thread ID
        
        Returns:
            dict with 'answer' and 'tools_used'
        """
        
        # Create initial state
        initial_state = {
            "messages": [HumanMessage(content=question)],
            "tools_used": []
        }
        
        # Execute graph (async)
        result = await self.graph.ainvoke(initial_state)
        
        # Extract final answer
        final_message = result["messages"][-1]
        
        return {
            "answer": final_message.content,
            "tools_used": result["tools_used"]
        }

# Create singleton instance
CUSTOM_AGENT_SERVICE = CustomAgentService()
CUSTOM_AGENT_SERVICE.initialize()
```

**Conceptos clave del Agente:**

1. **StateGraph**: Define el flujo como un grafo dirigido
2. **Nodes**: Funciones que procesan el estado
   - `llm`: Llama al LLM para razonar
   - `tools`: Ejecuta herramientas MCP
3. **Edges**: Conexiones entre nodos
   - `conditional_edges`: Decisión basada en estado
   - `add_edge`: Transición fija
4. **State**: Información compartida entre nodos
5. **System Prompt**: Instrucciones detalladas para el LLM

---

# 4. Sistema de Predicción con CTS Model

Esta es la parte más importante y compleja del sistema.

## 4.1 ¿Qué es el Cisco Time Series Model?

El **Cisco Time Series Model (CTS)** es un modelo foundation pre-entrenado para:
- **Forecasting zero-shot**: Predicciones sin entrenamiento específico
- **Detección de anomalías**: Identificar comportamientos inusuales
- **Series temporales**: Optimizado para métricas de observabilidad

### Características técnicas:

- **Arquitectura**: 50-layer Transformer
- **Pre-entrenamiento**: 300 mil millones de puntos de datos
- **Multiresolution**: Analiza en alta y baja resolución simultáneamente
- **Horizonte**: 2-10 horas de predicción
- **Resolución**: 1 o 5 minutos

---

## 4.2 Arquitectura del Sistema de Predicción

```
User Question: "Predice el CPU para 2 horas"
         ↓
┌─────────────────────────────────────────────────────────────┐
│  PASO 1: LangGraph Agent                                    │
│  LLM decide usar: forecast_resource_usage()                 │
└────────────────────────┬────────────────────────────────────┘
                         ▼
┌─────────────────────────────────────────────────────────────┐
│  PASO 2: MCP Tool - forecast_resource_usage()               │
│  (app/mcp_server/custom_server.py)                          │
└────────────────────────┬────────────────────────────────────┘
                         ▼
┌─────────────────────────────────────────────────────────────┐
│  PASO 3: Metrics Collector                                  │
│  (app/services/metrics_collector.py)                        │
│  • Autentica con Intersight (RSA-SHA256)                    │
│  • Query Apache Druid (Telemetry API)                       │
│  • Retorna: [65.2, 67.1, 68.5, ...] (últimas 24h)          │
└────────────────────────┬────────────────────────────────────┘
                         ▼
┌─────────────────────────────────────────────────────────────┐
│  PASO 4: CTS Forecaster                                     │
│  (app/services/cts_forecaster.py)                           │
│  • Selector: Real vs Mock                                   │
└────────────────────────┬────────────────────────────────────┘
                         ▼
┌─────────────────────────────────────────────────────────────┐
│  PASO 5: CTS Service API Call                               │
│  (app/services/cts_forecaster_real.py)                      │
│  POST http://cisco-cts-service:8004/forecast                │
│  Body: {"time_series": [...], "horizon_minutes": 120}       │
└────────────────────────┬────────────────────────────────────┘
                         ▼
┌─────────────────────────────────────────────────────────────┐
│  PASO 6: CTS Model Inference                                │
│  (cts-service/cts_api_service.py)                           │
│  • Load CiscoTsmMR model (PyTorch)                          │
│  • Multiresolution encoding                                 │
│  • 50-layer transformer inference                           │
│  • Generate forecasts + quantiles                           │
└────────────────────────┬────────────────────────────────────┘
                         ▼
┌─────────────────────────────────────────────────────────────┐
│  PASO 7: Analysis & Response                                │
│  (app/mcp_server/custom_server.py)                          │
│  • Analizar tendencias                                      │
│  • Detectar violaciones de SLO                              │
│  • Generar recomendaciones                                  │
└────────────────────────┬────────────────────────────────────┘
                         ▼
┌─────────────────────────────────────────────────────────────┐
│  PASO 8: Persistence                                        │
│  (app/services/forecast_persistence.py)                     │
│  • Guardar forecast en SQLite                               │
│  • 120 predicciones individuales                            │
└────────────────────────┬────────────────────────────────────┘
                         ▼
┌─────────────────────────────────────────────────────────────┐
│  PASO 9: Return to LLM                                      │
│  LLM genera respuesta en lenguaje natural                   │
└─────────────────────────────────────────────────────────────┘
```

---

## 4.3 Código Detallado: MCP Tool forecast_resource_usage

### Archivo: `app/mcp_server/custom_server.py`

```python
from fastmcp import FastMCP
from typing import Literal
import json
import logging

mcp = FastMCP("custom-cisco-server")
logger = logging.getLogger(__name__)

@mcp.tool()
async def forecast_resource_usage(
    resource_type: Literal["cpu", "memory", "health_score"],
    horizon_hours: int = 2
) -> str:
    """
    Predice el uso futuro de un recurso usando Cisco Time Series Model.
    
    Esta herramienta realiza predicción zero-shot de métricas de infraestructura
    para anticipar problemas antes de que ocurran.
    
    Args:
        resource_type: Tipo de recurso a predecir
            - "cpu": CPU utilization (%)
            - "memory": Memory utilization (%)
            - "health_score": ACI fabric health score (0-100)
        
        horizon_hours: Horizonte de predicción en horas (2-10)
            - Mínimo: 2 horas
            - Máximo: 10 horas
            - Recomendado: 2-4 horas para máxima precisión
    
    Returns:
        JSON string con análisis completo:
        {
            "current_value": 68.5,
            "forecast": {
                "in_1_hour": 72.3,
                "in_2_hours": 75.1,
                "trend": "increasing",
                "trend_rate": 0.12
            },
            "confidence_intervals": {
                "pessimistic_q10": 72.0,
                "expected_q50": 75.1,
                "optimistic_q90": 78.3
            },
            "slo_analysis": {
                "threshold": 90.0,
                "will_violate": false,
                "time_to_violation_minutes": null,
                "predicted_max": 75.1
            },
            "recommendations": [...]
        }
    
    Example:
        # Predecir CPU para próximas 2 horas
        result = await forecast_resource_usage("cpu", 2)
        
        # Predecir health score para 4 horas
        result = await forecast_resource_usage("health_score", 4)
    """
    
    try:
        logger.info(f"🔮 Starting forecast: {resource_type} for {horizon_hours}h")
        
        # ====================================================================
        # PARTE 1: OBTENER DATOS HISTÓRICOS
        # ====================================================================
        
        from services.metrics_collector import get_resource_history
        
        # Obtener últimas 24 horas de datos
        # Esto es necesario para que el CTS Model tenga suficiente contexto
        historical_data, timestamps = await get_resource_history(
            resource_type=resource_type,
            hours=24,
            resolution="1m"  # 1 dato por minuto = 1440 puntos
        )
        
        logger.info(f"📊 Fetched {len(historical_data)} historical points")
        
        if len(historical_data) < 512:
            # CTS Model requiere mínimo 512 puntos
            logger.warning(f"⚠️  Only {len(historical_data)} points available")
        
        # ====================================================================
        # PARTE 2: LLAMAR AL CTS MODEL
        # ====================================================================
        
        from services.cts_forecaster import get_forecaster
        
        forecaster = get_forecaster()  # Returns CTSForecasterReal or Mock
        horizon_minutes = horizon_hours * 60  # Convert to minutes
        
        logger.info(f"🤖 Calling CTS Model (horizon={horizon_minutes} minutes)...")
        
        # Llamada asíncrona al servicio CTS
        forecast_result = await forecaster.forecast(
            time_series=historical_data,
            horizon_minutes=horizon_minutes
        )
        
        logger.info(f"✅ Forecast received from CTS Model")
        
        # ====================================================================
        # PARTE 3: EXTRAER Y PROCESAR RESULTADOS
        # ====================================================================
        
        # forecast_result contiene:
        # {
        #   "mean": [72.1, 72.3, 72.5, ...],  # 120 valores (2 horas)
        #   "quantiles": {
        #     0.1: [68.0, 68.2, ...],  # Pessimistic bound
        #     0.5: [72.1, 72.3, ...],  # Median
        #     0.9: [76.2, 76.4, ...]   # Optimistic bound
        #   },
        #   "metadata": {
        #     "model_version": "cts-1.0",
        #     "input_length": 1440
        #   }
        # }
        
        mean_forecast = forecast_result['mean']
        quantiles = forecast_result.get('quantiles', {})
        
        # Extraer valores clave
        current_value = historical_data[-1]  # Último valor histórico
        predicted_1h = mean_forecast[59]     # Minuto 60 (índice 59)
        predicted_2h = mean_forecast[119] if len(mean_forecast) > 119 else mean_forecast[-1]
        
        # ====================================================================
        # PARTE 4: ANÁLISIS DE SLO (Service Level Objective)
        # ====================================================================
        
        # Definir umbrales según tipo de recurso
        slo_thresholds = {
            "cpu": 90.0,           # CPU no debe superar 90%
            "memory": 85.0,        # Memory no debe superar 85%
            "health_score": 80.0   # Health score no debe bajar de 80
        }
        
        slo_threshold = slo_thresholds.get(resource_type, 90.0)
        unit = "%" if resource_type != "health_score" else " points"
        
        # Detectar si se violará el SLO
        violations = []
        for i, val in enumerate(mean_forecast):
            if resource_type == "health_score":
                # Health score: violación si CAE por debajo
                if val < slo_threshold:
                    violations.append((i, val))
            else:
                # CPU/Memory: violación si SUBE por encima
                if val > slo_threshold:
                    violations.append((i, val))
        
        will_violate = len(violations) > 0
        time_to_violation = violations[0][0] if violations else None
        
        # ====================================================================
        # PARTE 5: CALCULAR TENDENCIA
        # ====================================================================
        
        # Tendencia lineal: pendiente entre primer y último valor
        trend_slope = (mean_forecast[-1] - mean_forecast[0]) / len(mean_forecast)
        
        if abs(trend_slope) < 0.01:
            trend = "stable"
        elif trend_slope > 0:
            trend = "increasing"
        else:
            trend = "decreasing"
        
        # ====================================================================
        # PARTE 6: CONSTRUIR ANÁLISIS COMPLETO
        # ====================================================================
        
        analysis = {
            "resource_type": resource_type,
            "current_value": round(current_value, 2),
            "unit": unit,
            "horizon_hours": horizon_hours,
            
            "forecast": {
                "in_1_hour": round(predicted_1h, 2),
                "in_2_hours": round(predicted_2h, 2),
                "trend": trend,
                "trend_rate": round(trend_slope, 4)
            },
            
            "confidence_intervals": {
                "pessimistic_q10": round(quantiles.get(0.1, [0])[min(119, len(mean_forecast)-1)], 2),
                "expected_q50": round(quantiles.get(0.5, mean_forecast)[min(119, len(mean_forecast)-1)], 2),
                "optimistic_q90": round(quantiles.get(0.9, [0])[min(119, len(mean_forecast)-1)], 2)
            },
            
            "slo_analysis": {
                "threshold": slo_threshold,
                "will_violate": will_violate,
                "time_to_violation_minutes": time_to_violation,
                "predicted_max": round(max(mean_forecast), 2) if resource_type != "health_score" else round(min(mean_forecast), 2)
            },
            
            "recommendations": []
        }
        
        # ====================================================================
        # PARTE 7: GENERAR RECOMENDACIONES
        # ====================================================================
        
        if will_violate:
            if resource_type == "cpu":
                analysis['recommendations'].append(
                    f"⚠️ ALERT: CPU will exceed {slo_threshold}% in {time_to_violation} minutes"
                )
                analysis['recommendations'].append(
                    "Consider scaling capacity or optimizing resource usage"
                )
                analysis['recommendations'].append(
                    "Review processes with high CPU consumption"
                )
            elif resource_type == "memory":
                analysis['recommendations'].append(
                    f"⚠️ ALERT: Memory will exceed {slo_threshold}% in {time_to_violation} minutes"
                )
                analysis['recommendations'].append(
                    "Consider adding memory or optimizing memory-intensive workloads"
                )
            elif resource_type == "health_score":
                analysis['recommendations'].append(
                    f"⚠️ ALERT: Health score will drop below {slo_threshold} in {time_to_violation} minutes"
                )
                analysis['recommendations'].append(
                    "Check for faults or connectivity issues in ACI fabric"
                )
        else:
            analysis['recommendations'].append(
                f"✅ {resource_type.upper()} will remain within acceptable limits"
            )
            if trend == "increasing" and resource_type != "health_score":
                analysis['recommendations'].append(
                    "Monitor trend - approaching threshold gradually"
                )
        
        # ====================================================================
        # PARTE 8: PERSISTIR EN BASE DE DATOS
        # ====================================================================
        
        try:
            from services.forecast_persistence import save_forecast
            
            forecast_run_id = await save_forecast(
                resource_type=resource_type,
                horizon_hours=horizon_hours,
                current_value=current_value,
                predicted_value=predicted_2h,
                mean_forecast=mean_forecast,
                quantiles=quantiles,
                slo_threshold=slo_threshold,
                will_violate=will_violate,
                time_to_violation_minutes=time_to_violation,
                model_version=forecast_result.get('metadata', {}).get('model_version', 'unknown'),
                is_mock=False,
                raw_response=json.dumps(forecast_result)
            )
            
            logger.info(f"💾 Forecast saved with ID: {forecast_run_id}")
            analysis['forecast_run_id'] = forecast_run_id
            
        except Exception as db_error:
            logger.warning(f"Failed to save forecast: {db_error}")
            # Don't fail the request if DB save fails
        
        # ====================================================================
        # PARTE 9: RETORNAR RESULTADO
        # ====================================================================
        
        logger.info(f"✅ Forecast complete: {resource_type} = {predicted_2h}{unit} in {horizon_hours}h")
        
        return json.dumps(analysis, indent=2)
        
    except Exception as e:
        logger.error(f"❌ Error in forecast: {str(e)}")
        return json.dumps({
            "error": str(e),
            "resource_type": resource_type,
            "horizon_hours": horizon_hours
        })
```

---

## 4.4 Código: Recolección de Métricas (Intersight Telemetry API)

### Archivo: `app/services/metrics_collector.py`

```python
import httpx
import json
import os
from datetime import datetime, timedelta
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.backends import default_backend
import base64
import hashlib
from email.utils import formatdate
import logging
import numpy as np

logger = logging.getLogger(__name__)

# Configuration from environment
INTERSIGHT_API_KEY = os.getenv("INTERSIGHT_API_KEY")
INTERSIGHT_SECRET_KEY = os.getenv("INTERSIGHT_SECRET_KEY")
INTERSIGHT_BASE_URL = os.getenv("INTERSIGHT_BASE_URL", "https://intersight.com/api/v1")
ALLOW_DEMO_MODE = os.getenv("ALLOW_DEMO_MODE", "true").lower() == "true"

# ============================================================================
# AUTHENTICATION - RSA-SHA256
# ============================================================================

def get_intersight_auth_header(method: str, path: str, body: str = ""):
    """
    Generate RSA-SHA256 authentication headers for Intersight API.
    
    Intersight uses a sophisticated authentication scheme:
    1. Create a "signing string" with request details
    2. Sign it with RSA private key
    3. Encode signature in base64
    4. Build Authorization header
    
    Args:
        method: HTTP method (GET, POST, etc.)
        path: API path (e.g., "/api/v1/telemetry/GroupBys")
        body: Request body (for POST/PUT)
    
    Returns:
        dict with headers: Date, Digest, Authorization, etc.
    """
    
    try:
        # 1. Prepare signing components
        date = formatdate(timeval=None, localtime=False, usegmt=True)
        host = "intersight.com"
        
        # 2. Calculate body digest (SHA-256)
        body_digest = base64.b64encode(
            hashlib.sha256(body.encode('utf-8')).digest()
        ).decode('utf-8')
        
        # 3. Build signing string
        # Format: (request-target)\nhost\ndate\ndigest
        signing_string = (
            f"(request-target): {method.lower()} {path}\n"
            f"host: {host}\n"
            f"date: {date}\n"
            f"digest: SHA-256={body_digest}"
        )
        
        logger.debug(f"Signing string:\n{signing_string}")
        
        # 4. Load private key from environment
        private_key = serialization.load_pem_private_key(
            INTERSIGHT_SECRET_KEY.encode('utf-8'),
            password=None,
            backend=default_backend()
        )
        
        # 5. Sign with RSA-SHA256
        signature = private_key.sign(
            signing_string.encode('utf-8'),
            padding.PKCS1v15(),
            hashes.SHA256()
        )
        
        # 6. Encode signature in base64
        signature_b64 = base64.b64encode(signature).decode('utf-8')
        
        # 7. Build Authorization header
        auth_header = (
            f'Signature keyId="{INTERSIGHT_API_KEY}",'
            f'algorithm="rsa-sha256",'
            f'headers="(request-target) host date digest",'
            f'signature="{signature_b64}"'
        )
        
        # 8. Return headers
        return {
            "Host": host,
            "Date": date,
            "Digest": f"SHA-256={body_digest}",
            "Authorization": auth_header,
            "Accept": "application/json",
            "Content-Type": "application/json"
        }
        
    except Exception as e:
        logger.error(f"Error generating auth header: {e}")
        raise

# ============================================================================
# TELEMETRY DATA COLLECTION
# ============================================================================

async def get_intersight_server_cpu_history(
    hours: int = 24,
    resolution: str = "1m"
) -> tuple:
    """
    Fetch CPU utilization history from Intersight using Apache Druid.
    
    Intersight Telemetry API uses Apache Druid for time-series data.
    Druid is a columnar database optimized for:
    - Fast aggregations
    - Time-series queries
    - Real-time analytics
    
    Args:
        hours: Number of hours of history to fetch
        resolution: Time resolution ("1m" = 1 minute, "5m" = 5 minutes)
    
    Returns:
        tuple: (values, timestamps)
            values: list of float (CPU utilization %)
            timestamps: list of str (ISO 8601 format)
    """
    
    try:
        logger.info(f"📊 Fetching CPU history: {hours}h, resolution={resolution}")
        
        # 1. Calculate time range
        end_time = datetime.utcnow()
        start_time = end_time - timedelta(hours=hours)
        
        # 2. Build Druid GroupBy query
        query_payload = {
            "queryType": "groupBy",
            
            # Data source (table in Druid)
            "dataSource": {
                "type": "table",
                "name": "PhysicalEntities"  # Hardware metrics table
            },
            
            # Granularity (time resolution)
            "granularity": {
                "type": "period",
                "period": f"PT{resolution.upper()}",  # PT1M = 1 minute
                "timeZone": "UTC"
            },
            
            # Time intervals (time range)
            "intervals": [
                f"{start_time.isoformat()}Z/{end_time.isoformat()}Z"
            ],
            
            # Dimensions (group by...)
            "dimensions": [],  # No grouping = aggregate all servers
            
            # Filter (where clause)
            "filter": {
                "type": "and",
                "fields": [
                    {
                        "type": "selector",
                        "dimension": "instrument.name",
                        "value": "system.cpu"  # CPU metric
                    }
                ]
            },
            
            # Aggregations (what to calculate)
            "aggregations": [
                {
                    "type": "doubleSum",
                    "name": "cpu_utilization",
                    "fieldName": "system.cpu.utilization"
                },
                {
                    "type": "count",
                    "name": "count"
                }
            ],
            
            # Post-aggregations (calculations after aggregation)
            "postAggregations": [
                {
                    "type": "expression",
                    "name": "avg_cpu",
                    "expression": "(cpu_utilization / count)"  # Average
                }
            ]
        }
        
        # 3. Prepare API call
        url = f"{INTERSIGHT_BASE_URL}/telemetry/GroupBys"
        body = json.dumps(query_payload)
        headers = get_intersight_auth_header("POST", "/api/v1/telemetry/GroupBys", body)
        
        logger.debug(f"Calling Intersight: {url}")
        
        # 4. Make HTTP request
        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(url, headers=headers, content=body)
            response.raise_for_status()
            data = response.json()
        
        logger.debug(f"Response status: {response.status_code}")
        logger.debug(f"Response data: {json.dumps(data, indent=2)[:500]}...")
        
        # 5. Parse response
        # Expected format:
        # [
        #   {"timestamp": "2025-11-27T10:00:00Z", "event": {"avg_cpu": 65.5}},
        #   {"timestamp": "2025-11-27T10:01:00Z", "event": {"avg_cpu": 66.2}},
        #   ...
        # ]
        
        results = data if isinstance(data, list) else []
        
        if not results:
            error_msg = (
                f"❌ NO TELEMETRY DATA available from Intersight for last {hours}h.\n"
                f"   This may indicate:\n"
                f"   - No data in specified time range\n"
                f"   - Telemetry license not active\n"
                f"   - Server MOID incorrect or not reporting metrics"
            )
            logger.error(error_msg)
            
            # Demo mode fallback
            if ALLOW_DEMO_MODE:
                logger.warning("⚠️  DEMO MODE: Using synthetic CPU data")
                return _generate_mock_cpu_data(hours, resolution)
            else:
                raise ValueError(error_msg)
        
        # 6. Extract values and timestamps
        values = []
        timestamps = []
        
        for item in results:
            timestamp = item.get("timestamp", "")
            event = item.get("event", {})
            avg_cpu = event.get("avg_cpu", 0)
            
            values.append(float(avg_cpu))
            timestamps.append(timestamp)
        
        logger.info(f"✅ Fetched {len(values)} CPU data points from Intersight")
        return values, timestamps
        
    except httpx.HTTPStatusError as e:
        logger.error(f"HTTP error: {e.response.status_code} - {e.response.text}")
        if ALLOW_DEMO_MODE:
            logger.warning("⚠️  DEMO MODE: HTTP error, using synthetic data")
            return _generate_mock_cpu_data(hours, resolution)
        else:
            raise
            
    except Exception as e:
        logger.error(f"Error fetching CPU data: {str(e)}")
        if ALLOW_DEMO_MODE:
            logger.warning(f"⚠️  DEMO MODE: Error, using synthetic data")
            return _generate_mock_cpu_data(hours, resolution)
        else:
            raise

# ============================================================================
# DEMO MODE - MOCK DATA GENERATION
# ============================================================================

def _generate_mock_cpu_data(hours: int, resolution: str) -> tuple:
    """
    Generate synthetic CPU data for demo purposes.
    
    Creates realistic-looking time series with:
    - Base level around 65-70%
    - Sinusoidal pattern (daily cycle)
    - Random noise
    - Occasional spikes
    """
    
    # Calculate number of points
    if resolution == "1m":
        points = hours * 60
    elif resolution == "5m":
        points = hours * 12
    else:
        points = hours * 60
    
    # Generate timestamps
    end_time = datetime.utcnow()
    start_time = end_time - timedelta(hours=hours)
    delta = (end_time - start_time) / points
    timestamps = [
        (start_time + delta * i).isoformat() + "Z"
        for i in range(points)
    ]
    
    # Generate values
    base = 68.0
    amplitude = 8.0
    noise_level = 2.0
    
    values = []
    for i in range(points):
        # Sinusoidal pattern (daily cycle)
        cycle = amplitude * np.sin(2 * np.pi * i / (24 * 60 / (hours / points)))
        
        # Random noise
        noise = np.random.normal(0, noise_level)
        
        # Occasional spikes
        if np.random.random() < 0.02:  # 2% chance
            spike = np.random.uniform(5, 15)
        else:
            spike = 0
        
        value = base + cycle + noise + spike
        value = max(50, min(95, value))  # Clamp between 50-95%
        values.append(round(value, 2))
    
    logger.info(f"📊 Generated {len(values)} mock CPU data points")
    return values, timestamps

# ============================================================================
# GENERIC RESOURCE HISTORY GETTER
# ============================================================================

async def get_resource_history(
    resource_type: str,
    hours: int = 24,
    resolution: str = "1m"
) -> tuple:
    """
    Get historical data for any resource type.
    
    Args:
        resource_type: "cpu", "memory", or "health_score"
        hours: Hours of history
        resolution: Time resolution
    
    Returns:
        tuple: (values, timestamps)
    """
    
    if resource_type == "cpu":
        return await get_intersight_server_cpu_history(hours, resolution)
    elif resource_type == "memory":
        return await get_intersight_server_memory_history(hours, resolution)
    elif resource_type == "health_score":
        return await get_aci_health_score_history(hours, resolution)
    else:
        raise ValueError(f"Unknown resource type: {resource_type}")
```

**Conceptos clave de Metrics Collector:**

1. **RSA-SHA256 Authentication**: Firma digital para seguridad
2. **Apache Druid**: Base de datos columnar para series temporales
3. **GroupBy Queries**: Agregaciones eficientes
4. **Demo Mode**: Fallback inteligente a datos sintéticos
5. **Error Handling**: Manejo robusto de errores de red/API

---

Continúo en el siguiente mensaje con el código del CTS Service y más detalles...

