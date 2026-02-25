# 🤖 AI Agents & Function Calling - GenAI Black Belt Assessment

## Topic 5: Understanding AI Agents and Function Calling

This directory contains comprehensive materials for understanding **AI Agents** and **Function Calling** - the core concepts behind your Cisco MCP Agent!

---

## 📋 Assessment Criteria

> **Understanding of AI Agents and function calling:** Able to describe the role and functionality of AI agents, including their ability to autonomously perform tasks. Demonstrate proficiency in implementing function calling within these agents to enhance their capabilities and interactions.

---

## 📚 Contents

### Documentation

| File | Description |
|------|-------------|
| `AI_Agents_Complete_Guide.md` | **Main Study Document** - Comprehensive guide on AI Agents |

### Practical Demonstrations

| Demo | File | Concepts Covered |
|------|------|------------------|
| Demo 1 | `demo_1_agent_concepts.py` | What are AI Agents, ReAct pattern |
| Demo 2 | `demo_2_function_calling.py` | Function/Tool calling implementation |
| Demo 3 | `demo_3_tool_definition.py` | Defining and structuring tools |
| Demo 4 | `demo_4_agent_loop.py` | Complete agent loop simulation |
| Demo 5 | `demo_5_cisco_agent_example.py` | Your Cisco MCP Agent walkthrough |

---

## 🚀 Quick Start

```bash
cd GenAI_BlackBelt/AI_Agents_Function_Calling
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python demo_1_agent_concepts.py
```

---

## 🎯 Key Learning Points

### The Agent Paradigm

```
TRADITIONAL LLM:                    AI AGENT:
──────────────────                  ─────────
Input → LLM → Output                Input → LLM ←→ Tools → Output
                                           ↑    ↓
Single response                            └────┘
No external actions                   Observe → Think → Act → Loop
```

### Core Agent Components

```
┌─────────────────────────────────────────────────────────────────┐
│                      AI AGENT ANATOMY                            │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  1. LLM (Brain)                                                  │
│     └── Reasoning, planning, decision making                    │
│                                                                  │
│  2. Tools (Hands)                                                │
│     └── Functions the agent can call to take actions            │
│                                                                  │
│  3. Memory (Context)                                             │
│     └── Conversation history, retrieved information             │
│                                                                  │
│  4. Orchestrator (Controller)                                    │
│     └── LangGraph: Manages state and workflow                   │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

### Your Cisco MCP Agent

```
User: "Check if CPU is high and predict next week"
                    │
                    ↓
┌──────────────────────────────────────────────────────────────┐
│                    CISCO MCP AGENT                            │
│                                                               │
│  LLM thinks: "I need to: 1) Get CPU metrics  2) Forecast"    │
│                    │                                          │
│                    ↓                                          │
│  Tool Call 1: get_intersight_metrics(metric="cpu")           │
│  Result: {cpu: 78%, timestamp: "..."}                        │
│                    │                                          │
│                    ↓                                          │
│  Tool Call 2: create_forecast(metric="cpu", days=7)          │
│  Result: {forecast: [...], trend: "increasing"}              │
│                    │                                          │
│                    ↓                                          │
│  LLM generates: "Your CPU is at 78% and predicted to         │
│                  reach 85% by next week. Consider scaling."  │
└──────────────────────────────────────────────────────────────┘
```

---

## 💡 This Is Your Project!

Everything in this topic directly applies to your Cisco MCP Agent:
- **Agent Loop**: LangGraph state machine
- **Function Calling**: MCP tools (Intersight, forecasting)
- **Autonomy**: Agent decides which tools to call
- **Human-in-the-Loop**: Approval for critical actions

---

*Last Updated: December 2024*


