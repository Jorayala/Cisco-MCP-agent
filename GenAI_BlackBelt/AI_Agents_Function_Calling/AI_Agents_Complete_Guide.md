# 🤖 AI Agents & Function Calling: Complete Guide

## Building Autonomous AI Systems

---

## Table of Contents

1. [What Are AI Agents?](#what-are-ai-agents)
2. [The ReAct Pattern](#the-react-pattern)
3. [Function Calling Fundamentals](#function-calling-fundamentals)
4. [Tool Definition Best Practices](#tool-definition-best-practices)
5. [Agent Architectures](#agent-architectures)
6. [LangGraph Implementation](#langgraph-implementation)
7. [Error Handling and Reliability](#error-handling-and-reliability)
8. [Human-in-the-Loop](#human-in-the-loop)
9. [Your Cisco MCP Agent](#your-cisco-mcp-agent)
10. [Assessment Q&A](#assessment-qa)

---

## What Are AI Agents?

### Definition

An **AI Agent** is a system that uses an LLM as its reasoning engine to autonomously plan and execute tasks by interacting with external tools and environments.

### From Chatbot to Agent

```
┌─────────────────────────────────────────────────────────────────┐
│              EVOLUTION: CHATBOT → AGENT                          │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  CHATBOT (Passive)                                               │
│  ─────────────────                                               │
│  User: "What's the weather in Paris?"                           │
│  Bot:  "I don't have access to weather data."                   │
│                                                                  │
│  LLM with RAG (Retrieval)                                        │
│  ────────────────────────                                        │
│  User: "What's the weather in Paris?"                           │
│  System: [Retrieves weather docs from knowledge base]           │
│  Bot:  "According to recent data, Paris is typically..."        │
│                                                                  │
│  AI AGENT (Autonomous)                                           │
│  ─────────────────────                                           │
│  User: "What's the weather in Paris?"                           │
│  Agent thinks: "I should call the weather API"                   │
│  Agent: [Calls get_weather(city="Paris")]                       │
│  Agent: "It's currently 18°C and sunny in Paris."               │
│                                                                  │
│  The agent ACTS on the world, not just retrieves/generates.     │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

### Key Characteristics of Agents

| Characteristic | Description | Example |
|----------------|-------------|---------|
| **Autonomy** | Makes decisions independently | Chooses which tool to call |
| **Goal-Directed** | Works toward specific objectives | "Monitor and alert if CPU > 80%" |
| **Tool Use** | Interacts with external systems | Calls APIs, databases |
| **Reasoning** | Plans multi-step solutions | "First check metrics, then forecast" |
| **Adaptability** | Handles unexpected situations | Retries on error, asks for clarification |

---

## The ReAct Pattern

### Reasoning + Acting

The **ReAct** (Reason + Act) pattern is the foundation of modern AI agents:

```
┌─────────────────────────────────────────────────────────────────┐
│                    ReAct PATTERN                                 │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  User: "Is my server healthy?"                                   │
│                                                                  │
│  THOUGHT: I need to check server metrics to determine health.   │
│           I should get CPU, memory, and disk usage.             │
│                                                                  │
│  ACTION: get_server_metrics(server_id="prod-1")                 │
│                                                                  │
│  OBSERVATION: {"cpu": 45%, "memory": 62%, "disk": 78%}          │
│                                                                  │
│  THOUGHT: CPU and memory are normal. Disk is getting high       │
│           but not critical. Overall server is healthy.          │
│                                                                  │
│  ACTION: respond_to_user                                         │
│                                                                  │
│  RESPONSE: "Your server is healthy. CPU at 45% and memory at    │
│             62% are normal. Disk usage is 78% - you may want    │
│             to plan for cleanup soon."                           │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

### The Agent Loop

```
                    ┌─────────────────┐
                    │     START       │
                    └────────┬────────┘
                             │
                             ▼
              ┌──────────────────────────────┐
              │   Receive input/observation  │
              └──────────────┬───────────────┘
                             │
                             ▼
              ┌──────────────────────────────┐
              │    THINK (LLM reasoning)     │
              │    "What should I do next?"  │
              └──────────────┬───────────────┘
                             │
                             ▼
              ┌──────────────────────────────┐
              │    Decide: Tool or Response? │
              └──────────────┬───────────────┘
                             │
              ┌──────────────┴───────────────┐
              │                              │
              ▼                              ▼
    ┌─────────────────┐            ┌─────────────────┐
    │   Call Tool     │            │  Final Response │
    │   (ACTION)      │            │      (END)      │
    └────────┬────────┘            └─────────────────┘
             │
             ▼
    ┌─────────────────┐
    │ Get Result      │
    │ (OBSERVATION)   │
    └────────┬────────┘
             │
             └──────────────────────┐
                                    │
                    ┌───────────────┘
                    │
                    ▼
              (Loop back to THINK)
```

---

## Function Calling Fundamentals

### What is Function Calling?

**Function calling** (also called **tool calling**) allows an LLM to output structured data that specifies which function to call and with what arguments.

```
┌─────────────────────────────────────────────────────────────────┐
│                    FUNCTION CALLING FLOW                         │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  1. Define tools with schemas                                    │
│     tools = [{                                                   │
│         "name": "get_weather",                                   │
│         "description": "Get weather for a city",                │
│         "parameters": {                                          │
│             "city": {"type": "string", "required": true}        │
│         }                                                        │
│     }]                                                           │
│                                                                  │
│  2. Send to LLM with user query                                  │
│     messages = [{"role": "user", "content": "Weather in NYC?"}] │
│     response = llm.chat(messages, tools=tools)                  │
│                                                                  │
│  3. LLM returns structured tool call                             │
│     response.tool_calls = [{                                     │
│         "name": "get_weather",                                   │
│         "arguments": {"city": "New York"}                       │
│     }]                                                           │
│                                                                  │
│  4. Execute the function                                         │
│     result = get_weather(city="New York")                       │
│     # Returns: {"temp": 22, "condition": "sunny"}               │
│                                                                  │
│  5. Send result back to LLM                                      │
│     messages.append({"role": "tool", "content": result})        │
│     final_response = llm.chat(messages)                          │
│     # "It's 22°C and sunny in New York!"                        │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

### Why Function Calling?

| Problem | Solution with Function Calling |
|---------|-------------------------------|
| LLMs can't access real-time data | Call APIs to get current info |
| LLMs can't take actions | Execute functions that do things |
| LLMs hallucinate facts | Ground responses in actual data |
| LLMs output unstructured text | Get structured, parseable output |

### OpenAI Function Calling Format

```python
tools = [
    {
        "type": "function",
        "function": {
            "name": "get_server_metrics",
            "description": "Get current metrics for a server",
            "parameters": {
                "type": "object",
                "properties": {
                    "server_id": {
                        "type": "string",
                        "description": "The server identifier"
                    },
                    "metric_type": {
                        "type": "string",
                        "enum": ["cpu", "memory", "disk", "network"],
                        "description": "Type of metric to retrieve"
                    }
                },
                "required": ["server_id"]
            }
        }
    }
]
```

---

## Tool Definition Best Practices

### 1. Clear, Specific Descriptions

```python
# ❌ Bad: Vague description
{
    "name": "do_thing",
    "description": "Does something with data"
}

# ✅ Good: Specific description
{
    "name": "get_cpu_metrics",
    "description": "Retrieves current CPU utilization percentage for a 
                    specified server. Returns usage over the last 5 minutes.
                    Use this when users ask about CPU load or performance."
}
```

### 2. Precise Parameter Schemas

```python
# ❌ Bad: No constraints
{
    "parameters": {
        "date": {"type": "string"}
    }
}

# ✅ Good: With format and constraints
{
    "parameters": {
        "date": {
            "type": "string",
            "format": "date",
            "description": "Date in YYYY-MM-DD format"
        },
        "metric": {
            "type": "string",
            "enum": ["cpu", "memory", "disk"],
            "description": "Metric type to query"
        }
    }
}
```

### 3. Provide Examples in Descriptions

```python
{
    "name": "search_logs",
    "description": """
        Search server logs for specific patterns.
        
        Examples:
        - search_logs(query="error", severity="high")
        - search_logs(query="timeout", time_range="1h")
        
        Returns up to 100 matching log entries.
    """
}
```

### 4. Handle Optional vs Required

```python
{
    "parameters": {
        "type": "object",
        "properties": {
            "server_id": {
                "type": "string",
                "description": "Server to query (required)"
            },
            "time_range": {
                "type": "string",
                "default": "1h",
                "description": "Time range (optional, default: 1h)"
            }
        },
        "required": ["server_id"]  # Only server_id is required
    }
}
```

---

## Agent Architectures

### 1. Simple ReAct Agent

```
User → LLM → Tool? → Execute → LLM → Response
              ↑          │
              └──────────┘
                 Loop
```

Best for: Simple tasks, single-tool scenarios

### 2. Plan-and-Execute Agent

```
User → Planner LLM → [Task1, Task2, Task3]
                           │
                           ↓
          Executor LLM → Tool → Result
                           │
                           ↓
                      Next task...
                           │
                           ↓
                     Final Response
```

Best for: Complex, multi-step tasks

### 3. Multi-Agent System

```
User → Router Agent → Specialist Agent 1 (Network)
                   → Specialist Agent 2 (Security)
                   → Specialist Agent 3 (Analytics)
                            │
                            ↓
                     Aggregator Agent
                            │
                            ↓
                     Final Response
```

Best for: Complex domains, parallel tasks

### 4. LangGraph State Machine (Your Agent)

```
┌─────────────────────────────────────────────────────────────────┐
│                    LANGGRAPH ARCHITECTURE                        │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│   State = {messages: [], current_action: None, ...}             │
│                                                                  │
│   ┌─────────┐    ┌─────────┐    ┌─────────┐                    │
│   │  START  │───→│  Agent  │───→│  Tools  │                    │
│   └─────────┘    │  Node   │←───│  Node   │                    │
│                  └────┬────┘    └─────────┘                    │
│                       │                                          │
│              has_tool_calls?                                     │
│              ┌────────┴────────┐                                │
│              │                 │                                 │
│              No               Yes                                │
│              │                 │                                 │
│              ↓                 └──→ Execute tools               │
│         ┌─────────┐                     │                       │
│         │   END   │                     │                       │
│         └─────────┘            (loop back to Agent)             │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

---

## LangGraph Implementation

### Core Concepts

```python
from langgraph.graph import StateGraph, MessagesState

# 1. State: What the agent tracks
class AgentState(MessagesState):
    """State persists across the agent loop."""
    # messages: list  # Inherited - conversation history
    current_tool: str = None
    tool_results: list = []

# 2. Nodes: Processing steps
def agent_node(state: AgentState):
    """LLM decides what to do."""
    response = llm.invoke(state["messages"])
    return {"messages": [response]}

def tool_node(state: AgentState):
    """Execute tool calls."""
    results = execute_tools(state["messages"][-1].tool_calls)
    return {"messages": results}

# 3. Edges: Flow control
def should_continue(state: AgentState):
    """Decide next step."""
    if state["messages"][-1].tool_calls:
        return "tools"
    return "end"

# 4. Build Graph
graph = StateGraph(AgentState)
graph.add_node("agent", agent_node)
graph.add_node("tools", tool_node)
graph.add_edge("__start__", "agent")
graph.add_conditional_edges("agent", should_continue)
graph.add_edge("tools", "agent")

app = graph.compile()
```

### Your Agent's Graph

```python
# Cisco MCP Agent Graph Structure
graph = StateGraph(AgentState)

# Nodes
graph.add_node("agent", call_llm_with_tools)
graph.add_node("tools", execute_mcp_tools)
graph.add_node("human_approval", request_approval)  # HITL

# Edges
graph.add_edge("__start__", "agent")
graph.add_conditional_edges("agent", route_decision, {
    "tools": "tools",
    "human": "human_approval",
    "end": "__end__"
})
graph.add_edge("tools", "agent")
graph.add_edge("human_approval", "agent")
```

---

## Error Handling and Reliability

### Common Failure Modes

| Failure | Cause | Solution |
|---------|-------|----------|
| Wrong tool selected | Ambiguous descriptions | Better tool descriptions |
| Invalid arguments | Schema mismatch | Validation + retry |
| Tool execution fails | API error | Retry with backoff |
| Infinite loop | No progress condition | Max iterations limit |
| Hallucinated tool | Tool not in list | Strict tool validation |

### Robust Agent Pattern

```python
def agent_with_error_handling(state):
    max_retries = 3
    
    for attempt in range(max_retries):
        try:
            # Get LLM response
            response = llm.invoke(state["messages"])
            
            # Validate tool calls
            if response.tool_calls:
                for call in response.tool_calls:
                    validate_tool_call(call)
            
            return {"messages": [response]}
            
        except InvalidToolError as e:
            # Ask LLM to reconsider
            error_msg = f"Invalid tool: {e}. Please try again."
            state["messages"].append(SystemMessage(error_msg))
            
        except Exception as e:
            if attempt == max_retries - 1:
                raise
            continue
    
    return {"messages": [AIMessage("I encountered an error.")]}
```

---

## Human-in-the-Loop

### When to Involve Humans

```
┌─────────────────────────────────────────────────────────────────┐
│                 HUMAN-IN-THE-LOOP (HITL)                         │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  REQUIRE APPROVAL FOR:                                           │
│  ─────────────────────                                           │
│  ✓ Destructive actions (delete, terminate, restart)            │
│  ✓ Actions with cost implications (scaling up, purchases)       │
│  ✓ Security-sensitive operations (permission changes)           │
│  ✓ Actions affecting production systems                         │
│                                                                  │
│  ALLOW AUTONOMOUS FOR:                                           │
│  ──────────────────────                                          │
│  ✓ Read-only queries (get metrics, list resources)             │
│  ✓ Non-destructive analysis (forecasting, reporting)           │
│  ✓ Low-risk actions in non-production                           │
│                                                                  │
│  IMPLEMENTATION:                                                 │
│  ──────────────                                                  │
│                                                                  │
│  Agent: "I need to restart server prod-1 to apply updates."    │
│  Agent: "This requires your approval. Proceed? [Yes/No]"        │
│                                                                  │
│  User: "Yes"                                                     │
│                                                                  │
│  Agent: [Executes restart]                                       │
│  Agent: "Server prod-1 has been restarted successfully."        │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

### HITL in LangGraph

```python
def check_requires_approval(state):
    last_msg = state["messages"][-1]
    
    high_risk_tools = ["restart_server", "delete_resource", "scale_up"]
    
    if last_msg.tool_calls:
        for call in last_msg.tool_calls:
            if call["name"] in high_risk_tools:
                return "human_approval"
    
    return "tools"

def human_approval_node(state):
    """Request and wait for human approval."""
    pending_action = state["messages"][-1].tool_calls[0]
    
    # In real implementation, this would pause and wait
    # for user input through your frontend
    
    approval_request = f"""
    ⚠️ APPROVAL REQUIRED
    
    Action: {pending_action['name']}
    Arguments: {pending_action['arguments']}
    
    Do you approve this action? [Approve/Reject]
    """
    
    return {"pending_approval": pending_action}
```

---

## Your Cisco MCP Agent

### Architecture Mapping

```
┌─────────────────────────────────────────────────────────────────┐
│               YOUR CISCO MCP AGENT                               │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  COMPONENT              IMPLEMENTATION                           │
│  ─────────────────────────────────────────────────────────────  │
│                                                                  │
│  LLM (Brain)            GPT-4 / Claude via API                  │
│                         - Understands user queries               │
│                         - Decides tool calls                     │
│                         - Generates responses                    │
│                                                                  │
│  Tools (Hands)          MCP Server Tools:                        │
│                         - get_intersight_metrics                 │
│                         - create_forecast (Cisco TSM)            │
│                         - list_servers                           │
│                         - get_alerts                             │
│                                                                  │
│  Orchestrator           LangGraph:                               │
│                         - Manages conversation state             │
│                         - Routes between agent/tools             │
│                         - Handles HITL                           │
│                                                                  │
│  Memory                 Message history in state                 │
│                         - Preserves context                      │
│                         - Enables follow-up questions            │
│                                                                  │
│  RAG (Optional)         Documentation retrieval                  │
│                         - Network runbooks                       │
│                         - Troubleshooting guides                 │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

### Example Interaction

```
USER: "My web server seems slow. Can you check what's going on 
       and predict if it will get worse?"

AGENT THINKING:
"User wants to investigate slow web server. I should:
1. Get current metrics (CPU, memory, network)
2. Look for anomalies
3. Create a forecast to predict trends"

TOOL CALL 1: get_intersight_metrics
Arguments: {server_id: "web-prod-1", metrics: ["cpu", "memory", "network"]}

RESULT: {
    cpu: 78%, 
    memory: 82%, 
    network_latency: 45ms (normal: 10ms)
}

AGENT THINKING:
"High CPU and memory, very high latency. Let me forecast..."

TOOL CALL 2: create_forecast
Arguments: {metric: "cpu", server_id: "web-prod-1", horizon_days: 7}

RESULT: {
    forecast: [80%, 82%, 85%, 88%, 91%, 93%, 95%],
    trend: "increasing",
    confidence: 0.89
}

AGENT RESPONSE:
"I found the issue with your web server:

📊 Current Status:
- CPU: 78% (elevated)
- Memory: 82% (high) 
- Network Latency: 45ms (4.5x normal)

🔮 Forecast (next 7 days):
CPU is trending upward and predicted to reach 95% by next week.

💡 Recommendations:
1. Investigate high-latency network calls
2. Check for memory leaks
3. Consider scaling up before CPU becomes critical

Would you like me to set up an alert for when CPU exceeds 85%?"
```

---

## Assessment Q&A

### Q1: What is an AI Agent and how does it differ from a chatbot?

**Answer:** An AI Agent is a system that uses an LLM to autonomously reason about tasks and take actions in the real world through tools. Unlike a chatbot that only generates text responses, an agent can:
- Make decisions about which actions to take
- Call external functions/APIs
- Observe results and adapt
- Complete multi-step tasks
- Interact with systems and databases

The key difference is **autonomy** and **action** - agents act on the world, not just respond.

### Q2: Explain the ReAct pattern.

**Answer:** ReAct (Reasoning + Acting) is the core pattern for AI agents:
1. **Thought**: LLM reasons about what to do next
2. **Action**: LLM specifies a tool to call with arguments
3. **Observation**: System executes tool and returns result
4. **Loop**: Process repeats until task is complete

This pattern grounds LLM reasoning in real-world observations, reducing hallucination and enabling complex task completion.

### Q3: How does function calling work?

**Answer:** Function calling allows LLMs to output structured data instead of free text:
1. **Define tools**: Provide JSON schemas describing available functions
2. **Query**: Send user message with tool definitions to LLM
3. **Tool call output**: LLM returns which function to call and arguments
4. **Execute**: Your code calls the actual function
5. **Return result**: Send function output back to LLM
6. **Final response**: LLM generates user-facing response

This enables LLMs to reliably invoke external functionality.

### Q4: How do you ensure agent reliability?

**Answer:**
- **Validation**: Verify tool calls match expected schema
- **Retry logic**: Retry failed operations with backoff
- **Max iterations**: Limit loops to prevent infinite cycles
- **Error handling**: Gracefully handle and communicate failures
- **Human-in-the-loop**: Require approval for high-risk actions
- **Logging**: Track all decisions and actions for debugging

### Q5: Describe your Cisco MCP Agent architecture.

**Answer:** My Cisco MCP Agent uses LangGraph to orchestrate an agent loop:

1. **LLM (GPT-4/Claude)**: Reasons about user queries and decides actions
2. **MCP Tools**: 
   - Intersight API for server metrics
   - Cisco Time Series Model for forecasting
   - Alert creation and management
3. **LangGraph**: State machine managing the agent loop
4. **HITL**: Approval workflow for critical actions

The agent receives user queries, decides which tools to call, executes them, observes results, and generates helpful responses—all autonomously.

---

## Summary

AI Agents represent the evolution from passive LLMs to autonomous systems that can:

1. **Reason** about complex tasks
2. **Plan** multi-step solutions
3. **Act** through function calling
4. **Observe** and adapt to results
5. **Complete** real-world tasks

Your Cisco MCP Agent demonstrates all of these capabilities, using LangGraph for orchestration and MCP tools for network management!

---

*Last Updated: December 2024*


