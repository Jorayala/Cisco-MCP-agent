#!/usr/bin/env python3
"""
Demo 5: Your Cisco MCP Agent Walkthrough
==========================================

This script provides a detailed walkthrough of YOUR Cisco MCP Agent,
connecting all the concepts to your actual implementation.

Author: AI Knowledge Demo
"""

import matplotlib.pyplot as plt


def cisco_agent_overview():
    """Provide overview of the Cisco MCP Agent."""
    print("\n" + "="*60)
    print("YOUR CISCO MCP AGENT")
    print("="*60)
    
    overview = """
    ┌─────────────────────────────────────────────────────────────────┐
    │               CISCO MCP AGENT ARCHITECTURE                       │
    ├─────────────────────────────────────────────────────────────────┤
    │                                                                  │
    │  PURPOSE:                                                        │
    │  ─────────                                                       │
    │  An AI-powered network management assistant that can:           │
    │  • Query Cisco Intersight for server metrics                    │
    │  • Generate forecasts using Cisco Time Series Model             │
    │  • Create alerts and recommendations                            │
    │  • Support Human-in-the-Loop for critical actions               │
    │                                                                  │
    │  TECHNOLOGY STACK:                                               │
    │  ─────────────────                                               │
    │  • LLM: GPT-4 or Claude (via API)                               │
    │  • Orchestration: LangGraph                                      │
    │  • Tools: MCP (Model Context Protocol) Server                   │
    │  • Backend: FastAPI                                              │
    │  • Frontend: React/TypeScript                                    │
    │  • Data: Cisco Intersight API + Cisco TSM                       │
    │                                                                  │
    │  KEY FEATURES:                                                   │
    │  ─────────────                                                   │
    │  ✓ Natural language interface to network data                   │
    │  ✓ Autonomous tool selection and execution                      │
    │  ✓ Time series forecasting for capacity planning                │
    │  ✓ Human approval for high-risk operations                      │
    │  ✓ Conversation memory and context                              │
    │                                                                  │
    └─────────────────────────────────────────────────────────────────┘
    """
    print(overview)


def show_agent_components():
    """Show the main components of the agent."""
    print("\n" + "="*60)
    print("AGENT COMPONENTS")
    print("="*60)
    
    components = """
    ┌─────────────────────────────────────────────────────────────────┐
    │                     COMPONENT BREAKDOWN                          │
    ├─────────────────────────────────────────────────────────────────┤
    │                                                                  │
    │  1. LLM (The Brain)                                              │
    │  ────────────────────                                            │
    │  • Model: GPT-4 / Claude                                         │
    │  • Role: Understands queries, decides actions, generates output │
    │  • Location: app/flows/custom_agent.py                          │
    │                                                                  │
    │  2. LANGGRAPH (The Orchestrator)                                 │
    │  ─────────────────────────────────                               │
    │  • Manages state machine workflow                                │
    │  • Defines nodes: agent, tools, human_approval                  │
    │  • Handles routing between nodes                                 │
    │  • Location: app/flows/custom_agent.py                          │
    │                                                                  │
    │  3. MCP TOOLS (The Hands)                                        │
    │  ───────────────────────                                         │
    │  • get_intersight_metrics: Query Cisco Intersight               │
    │  • create_forecast: Use Cisco TSM for predictions               │
    │  • list_servers: Get available servers                          │
    │  • create_alert: Set up monitoring alerts                       │
    │  • Location: app/mcp_server/                                    │
    │                                                                  │
    │  4. HITL MANAGER (The Safety Net)                                │
    │  ──────────────────────────────────                              │
    │  • Identifies high-risk actions                                  │
    │  • Pauses for human approval                                     │
    │  • Location: app/flows/hitl_manager.py                          │
    │                                                                  │
    │  5. FRONTEND (The Interface)                                     │
    │  ────────────────────────────                                    │
    │  • React + TypeScript chat interface                            │
    │  • Real-time streaming responses                                 │
    │  • Location: frontend/                                           │
    │                                                                  │
    └─────────────────────────────────────────────────────────────────┘
    """
    print(components)


def example_interaction():
    """Show a complete example interaction."""
    print("\n" + "="*60)
    print("EXAMPLE INTERACTION")
    print("="*60)
    
    interaction = """
    ═══════════════════════════════════════════════════════════════════
    USER: "My production web server seems slow. What's going on 
           and what should I do?"
    ═══════════════════════════════════════════════════════════════════
    
    ┌─────────────────────────────────────────────────────────────────┐
    │  STEP 1: LangGraph receives message, routes to AGENT node       │
    └─────────────────────────────────────────────────────────────────┘
    
    🧠 LLM THINKING:
       "User has a slow web server. I need to:
        1. Check current metrics (CPU, memory, network)
        2. Look for anomalies
        3. Possibly forecast if issues will persist"
    
    ⚡ TOOL CALL 1:
       get_intersight_metrics(
           server_id="prod-web-1",
           metrics=["cpu", "memory", "network"]
       )
    
    ┌─────────────────────────────────────────────────────────────────┐
    │  STEP 2: LangGraph routes to TOOLS node, executes function      │
    └─────────────────────────────────────────────────────────────────┘
    
    👁️ OBSERVATION:
       {
           "cpu": 87,
           "memory": 72,
           "network_latency_ms": 145,
           "normal_latency_ms": 25
       }
    
    ┌─────────────────────────────────────────────────────────────────┐
    │  STEP 3: Result added to state, routes back to AGENT           │
    └─────────────────────────────────────────────────────────────────┘
    
    🧠 LLM THINKING:
       "CPU is high (87%), latency is 6x normal. I should forecast
        to see if this will get worse."
    
    ⚡ TOOL CALL 2:
       create_forecast(
           metric="cpu",
           server_id="prod-web-1",
           horizon_days=3
       )
    
    👁️ OBSERVATION:
       {
           "forecast": [89, 92, 95],
           "trend": "increasing",
           "confidence": 0.91
       }
    
    ┌─────────────────────────────────────────────────────────────────┐
    │  STEP 4: LLM has enough info, generates final response          │
    └─────────────────────────────────────────────────────────────────┘
    
    💬 RESPONSE:
       "I've identified the issue with your production web server:
       
       📊 Current Status:
       • CPU: 87% (HIGH - threshold is 70%)
       • Memory: 72% (elevated but acceptable)
       • Network Latency: 145ms (6x higher than normal 25ms)
       
       🔮 Forecast (next 3 days):
       CPU is trending upward: 89% → 92% → 95%
       
       ⚠️ The server will likely become unresponsive within 3 days.
       
       💡 Recommended Actions:
       1. IMMEDIATE: Check for runaway processes consuming CPU
       2. SHORT-TERM: Scale up or add load balancing
       3. LONG-TERM: Review application performance
       
       Would you like me to:
       - Set up an alert for when CPU exceeds 90%?
       - Create a detailed performance report?"
    
    ═══════════════════════════════════════════════════════════════════
    """
    print(interaction)


def visualize_cisco_agent():
    """Visualize the Cisco MCP Agent architecture."""
    print("\n" + "="*60)
    print("ARCHITECTURE VISUALIZATION")
    print("="*60)
    
    fig, ax = plt.subplots(figsize=(14, 10))
    
    # Main components
    components = {
        'User': (0.1, 0.5, 0.08, '#3498db'),
        'Frontend\n(React)': (0.25, 0.5, 0.1, '#1abc9c'),
        'FastAPI\nBackend': (0.45, 0.5, 0.1, '#9b59b6'),
        'LangGraph\nAgent': (0.65, 0.5, 0.12, '#e74c3c'),
        'GPT-4/\nClaude': (0.85, 0.7, 0.08, '#f39c12'),
        'MCP\nTools': (0.85, 0.3, 0.08, '#2ecc71'),
    }
    
    # Draw components
    for name, (x, y, size, color) in components.items():
        circle = plt.Circle((x, y), size, color=color, zorder=5)
        ax.add_patch(circle)
        ax.text(x, y, name, ha='center', va='center', 
                fontsize=9, fontweight='bold', color='white', zorder=6)
    
    # Arrows
    arrows = [
        (0.18, 0.5, 0.15, 0.5, 'Query'),
        (0.35, 0.5, 0.35, 0.5, 'API'),
        (0.55, 0.5, 0.53, 0.5, 'State'),
        (0.77, 0.55, 0.77, 0.65, 'LLM'),
        (0.77, 0.45, 0.77, 0.38, 'Tools'),
    ]
    
    for x1, y1, x2, y2, label in arrows:
        ax.annotate('', xy=(x2 + 0.08, y2), xytext=(x1, y1),
                   arrowprops=dict(arrowstyle='->', color='gray', lw=2))
    
    # External services
    services = [
        ('Cisco\nIntersight', 0.95, 0.4),
        ('Cisco\nTSM', 0.95, 0.2),
    ]
    
    for name, x, y in services:
        rect = plt.Rectangle((x-0.05, y-0.06), 0.1, 0.12,
                             facecolor='lightblue', edgecolor='navy', zorder=3)
        ax.add_patch(rect)
        ax.text(x, y, name, ha='center', va='center', fontsize=8)
        ax.annotate('', xy=(x-0.05, y), xytext=(0.93, 0.3),
                   arrowprops=dict(arrowstyle='->', color='navy', lw=1.5))
    
    ax.set_xlim(0, 1.05)
    ax.set_ylim(0, 1)
    ax.axis('off')
    ax.set_title('Cisco MCP Agent Architecture\nYour Implementation', fontsize=14)
    
    plt.tight_layout()
    plt.savefig('output_cisco_agent.png', dpi=150)
    plt.close()
    print("   ✅ Saved: output_cisco_agent.png")


def key_code_locations():
    """Show key code locations in the project."""
    print("\n" + "="*60)
    print("KEY CODE LOCATIONS")
    print("="*60)
    
    locations = """
    ┌─────────────────────────────────────────────────────────────────┐
    │                    CODE REFERENCE                                │
    ├─────────────────────────────────────────────────────────────────┤
    │                                                                  │
    │  AGENT CORE:                                                     │
    │  app/flows/custom_agent.py                                      │
    │  └── LangGraph state machine, agent node, routing               │
    │                                                                  │
    │  HUMAN-IN-THE-LOOP:                                              │
    │  app/flows/hitl_manager.py                                      │
    │  └── Approval workflow for critical actions                     │
    │                                                                  │
    │  MCP TOOLS:                                                      │
    │  app/mcp_server/custom_server.py                                │
    │  └── Tool definitions and implementations                       │
    │                                                                  │
    │  API ENDPOINTS:                                                  │
    │  app/routers/custom_agent_router.py                             │
    │  └── FastAPI routes for agent interaction                       │
    │                                                                  │
    │  FORECASTING:                                                    │
    │  app/services/cts_forecaster.py                                 │
    │  └── Cisco Time Series Model integration                        │
    │                                                                  │
    │  FRONTEND:                                                       │
    │  frontend/src/components/Chat.tsx                               │
    │  └── React chat interface                                        │
    │                                                                  │
    └─────────────────────────────────────────────────────────────────┘
    """
    print(locations)


def main():
    """Run the Cisco agent walkthrough."""
    print("\n" + "🤖"*30)
    print("\n   CISCO MCP AGENT WALKTHROUGH")
    print("   Your Implementation Explained")
    print("\n" + "🤖"*30)
    
    cisco_agent_overview()
    show_agent_components()
    example_interaction()
    visualize_cisco_agent()
    key_code_locations()
    
    print("\n" + "="*60)
    print("DEMONSTRATION COMPLETE")
    print("="*60)
    print("\n📁 Generated files:")
    print("   - output_cisco_agent.png")
    print("\n🎯 THIS IS YOUR PROJECT!")
    print("   Everything in this topic directly maps to your Cisco MCP Agent.")
    print("   Use this material to explain your implementation to the panel.\n")


if __name__ == "__main__":
    main()


