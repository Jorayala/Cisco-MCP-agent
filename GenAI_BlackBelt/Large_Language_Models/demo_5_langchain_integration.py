#!/usr/bin/env python3
"""
Demo 5: LangChain/LangGraph Integration
========================================

This script demonstrates how LLMs integrate with LangChain and LangGraph
for building AI agents like the Cisco MCP Agent.

Author: AI Knowledge Demo
"""

import numpy as np
import matplotlib.pyplot as plt


def explain_langchain_architecture():
    """Explain LangChain architecture."""
    print("\n" + "="*60)
    print("LANGCHAIN/LANGGRAPH ARCHITECTURE")
    print("="*60)
    
    architecture = """
    ┌─────────────────────────────────────────────────────────────────┐
    │                LANGCHAIN/LANGGRAPH STACK                         │
    ├─────────────────────────────────────────────────────────────────┤
    │                                                                  │
    │  YOUR APPLICATION                                                │
    │  ═════════════════                                               │
    │  ┌───────────────────────────────────────────────────────────┐  │
    │  │                    LANGGRAPH                               │  │
    │  │  Orchestrates agent workflow as a state graph              │  │
    │  │                                                            │  │
    │  │  ┌─────────┐    ┌──────────┐    ┌─────────┐              │  │
    │  │  │  Input  │───→│  Agent   │───→│  Tools  │              │  │
    │  │  │  Node   │    │   Node   │    │  Node   │              │  │
    │  │  └─────────┘    └────┬─────┘    └────┬────┘              │  │
    │  │                      │               │                    │  │
    │  │                      └───────────────┘                    │  │
    │  │                            │                              │  │
    │  │                      ┌─────┴─────┐                        │  │
    │  │                      │  Output   │                        │  │
    │  │                      │   Node    │                        │  │
    │  │                      └───────────┘                        │  │
    │  └───────────────────────────────────────────────────────────┘  │
    │                          │                                       │
    │  ┌───────────────────────┴───────────────────────────────────┐  │
    │  │                    LANGCHAIN                               │  │
    │  │  Abstractions for LLMs, prompts, chains, tools             │  │
    │  │                                                            │  │
    │  │  • ChatModels: GPT-4, Claude, LLaMA                       │  │
    │  │  • Prompts: Templates, few-shot examples                   │  │
    │  │  • Tools: Function calling, API integrations               │  │
    │  │  • Memory: Conversation history                            │  │
    │  │  • Retrievers: RAG, vector stores                          │  │
    │  └───────────────────────────────────────────────────────────┘  │
    │                          │                                       │
    │  ┌───────────────────────┴───────────────────────────────────┐  │
    │  │                    LLM PROVIDER                            │  │
    │  │  OpenAI API / Anthropic API / Self-hosted                  │  │
    │  └───────────────────────────────────────────────────────────┘  │
    │                                                                  │
    └─────────────────────────────────────────────────────────────────┘
    """
    print(architecture)


def show_agent_flow():
    """Show the flow of an agent handling a request."""
    print("\n" + "="*60)
    print("AGENT REQUEST FLOW")
    print("="*60)
    
    flow = """
    USER: "What's my server's CPU usage and should I be worried?"
    
    ┌─────────────────────────────────────────────────────────────────┐
    │  STEP 1: USER INPUT                                              │
    ├─────────────────────────────────────────────────────────────────┤
    │  Message added to conversation state                             │
    │  State: {messages: [HumanMessage("What's my server...")]}       │
    └─────────────────────────────────────────────────────────────────┘
                               ↓
    ┌─────────────────────────────────────────────────────────────────┐
    │  STEP 2: AGENT NODE (LLM Call #1)                                │
    ├─────────────────────────────────────────────────────────────────┤
    │  System: "You are a network monitoring assistant..."            │
    │  Tools available: [get_metrics, get_forecast, create_alert]     │
    │                                                                  │
    │  LLM thinks: "User wants CPU metrics. I should call get_metrics"│
    │                                                                  │
    │  LLM Output:                                                     │
    │  AIMessage(tool_calls=[{                                         │
    │      "name": "get_metrics",                                      │
    │      "args": {"metric": "cpu", "server_id": "default"}          │
    │  }])                                                             │
    └─────────────────────────────────────────────────────────────────┘
                               ↓
    ┌─────────────────────────────────────────────────────────────────┐
    │  STEP 3: TOOLS NODE                                              │
    ├─────────────────────────────────────────────────────────────────┤
    │  Execute: get_metrics(metric="cpu", server_id="default")        │
    │                                                                  │
    │  Result: {"cpu_usage": 78, "timestamp": "2024-12-19T10:00:00"}  │
    │                                                                  │
    │  Add to state as ToolMessage                                     │
    └─────────────────────────────────────────────────────────────────┘
                               ↓
    ┌─────────────────────────────────────────────────────────────────┐
    │  STEP 4: AGENT NODE (LLM Call #2)                                │
    ├─────────────────────────────────────────────────────────────────┤
    │  Context includes: User question + Tool result                   │
    │                                                                  │
    │  LLM thinks: "CPU is 78%, which is elevated. I should explain   │
    │              this and give recommendations."                     │
    │                                                                  │
    │  LLM Output:                                                     │
    │  AIMessage(content="Your server's CPU usage is at 78%. This is  │
    │  above the recommended 70% threshold. You should consider:       │
    │  1. Checking for resource-heavy processes                        │
    │  2. Scaling up if this is sustained                              │
    │  Would you like me to set up an alert?")                        │
    └─────────────────────────────────────────────────────────────────┘
                               ↓
    ┌─────────────────────────────────────────────────────────────────┐
    │  STEP 5: OUTPUT TO USER                                          │
    ├─────────────────────────────────────────────────────────────────┤
    │  Response displayed in chat interface                            │
    │  Conversation state preserved for follow-up questions           │
    └─────────────────────────────────────────────────────────────────┘
    """
    print(flow)


def code_example():
    """Show code example for LangGraph agent."""
    print("\n" + "="*60)
    print("CODE EXAMPLE: LANGGRAPH AGENT")
    print("="*60)
    
    code = '''
    # Simplified LangGraph Agent Structure
    
    from langchain_openai import ChatOpenAI
    from langgraph.graph import StateGraph, MessagesState
    from langgraph.prebuilt import ToolNode
    
    # 1. Define tools
    @tool
    def get_metrics(metric: str, server_id: str) -> dict:
        """Get server metrics from Intersight."""
        # Call Intersight API
        return {"cpu_usage": 78, "memory": 65}
    
    @tool
    def create_forecast(metric: str, horizon: int) -> dict:
        """Create metric forecast using Cisco TSM."""
        # Call forecasting service
        return {"forecast": [...], "confidence": 0.95}
    
    # 2. Initialize LLM with tools
    llm = ChatOpenAI(model="gpt-4", temperature=0)
    tools = [get_metrics, create_forecast]
    llm_with_tools = llm.bind_tools(tools)
    
    # 3. Define agent node
    def agent_node(state: MessagesState):
        response = llm_with_tools.invoke(state["messages"])
        return {"messages": [response]}
    
    # 4. Define routing logic
    def should_continue(state: MessagesState):
        last_message = state["messages"][-1]
        if last_message.tool_calls:
            return "tools"  # Go to tool node
        return "end"  # Finish
    
    # 5. Build graph
    graph = StateGraph(MessagesState)
    graph.add_node("agent", agent_node)
    graph.add_node("tools", ToolNode(tools))
    
    graph.add_edge("__start__", "agent")
    graph.add_conditional_edges("agent", should_continue)
    graph.add_edge("tools", "agent")  # Loop back
    
    # 6. Compile and run
    app = graph.compile()
    
    result = app.invoke({
        "messages": [HumanMessage("Check CPU usage")]
    })
    '''
    print(code)


def visualize_graph():
    """Visualize the agent graph."""
    print("\n" + "="*60)
    print("AGENT GRAPH VISUALIZATION")
    print("="*60)
    
    fig, ax = plt.subplots(figsize=(12, 8))
    
    # Node positions
    nodes = {
        'START': (0.1, 0.5),
        'Agent': (0.4, 0.5),
        'Tools': (0.7, 0.7),
        'END': (0.9, 0.5),
    }
    
    # Draw nodes
    for name, (x, y) in nodes.items():
        if name in ['START', 'END']:
            circle = plt.Circle((x, y), 0.05, color='gray', zorder=5)
            ax.add_patch(circle)
            ax.text(x, y, name, ha='center', va='center', fontsize=10, fontweight='bold')
        else:
            rect = plt.Rectangle((x-0.08, y-0.08), 0.16, 0.16, 
                                 color='steelblue' if name == 'Agent' else 'coral',
                                 zorder=5)
            ax.add_patch(rect)
            ax.text(x, y, name, ha='center', va='center', fontsize=12, 
                   fontweight='bold', color='white')
    
    # Draw edges
    ax.annotate('', xy=(0.32, 0.5), xytext=(0.15, 0.5),
               arrowprops=dict(arrowstyle='->', color='black', lw=2))
    ax.text(0.23, 0.55, 'input', ha='center', fontsize=9)
    
    # Agent to Tools
    ax.annotate('', xy=(0.62, 0.65), xytext=(0.48, 0.55),
               arrowprops=dict(arrowstyle='->', color='green', lw=2))
    ax.text(0.55, 0.65, 'has_tool_call', ha='center', fontsize=9, color='green')
    
    # Tools back to Agent
    ax.annotate('', xy=(0.48, 0.55), xytext=(0.62, 0.62),
               arrowprops=dict(arrowstyle='->', color='blue', lw=2,
                              connectionstyle='arc3,rad=-0.3'))
    ax.text(0.55, 0.5, 'result', ha='center', fontsize=9, color='blue')
    
    # Agent to END
    ax.annotate('', xy=(0.85, 0.5), xytext=(0.48, 0.5),
               arrowprops=dict(arrowstyle='->', color='black', lw=2))
    ax.text(0.65, 0.45, 'no_tool_call', ha='center', fontsize=9)
    
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.set_aspect('equal')
    ax.axis('off')
    ax.set_title('LangGraph Agent State Machine\n(Cisco MCP Agent Structure)', fontsize=14)
    
    # Legend
    ax.text(0.5, 0.15, 
            'Agent Node: LLM decides action\n'
            'Tools Node: Executes function calls\n'
            'Loop continues until no more tool calls',
            ha='center', va='center', fontsize=10,
            bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
    
    plt.tight_layout()
    plt.savefig('output_langgraph_agent.png', dpi=150)
    plt.close()
    print("   ✅ Saved: output_langgraph_agent.png")


def main():
    """Run all integration demonstrations."""
    print("\n" + "🤖"*30)
    print("\n   LANGCHAIN/LANGGRAPH INTEGRATION")
    print("   Building AI Agents with LLMs")
    print("\n" + "🤖"*30)
    
    explain_langchain_architecture()
    show_agent_flow()
    code_example()
    visualize_graph()
    
    print("\n" + "="*60)
    print("DEMONSTRATION COMPLETE")
    print("="*60)
    print("\n📁 Generated files:")
    print("   - output_langgraph_agent.png")
    print("\n💡 Key takeaways:")
    print("   1. LangGraph orchestrates agent as state machine")
    print("   2. LLM decides when/which tools to call")
    print("   3. Agent loops: LLM → Tools → LLM until done")
    print("   4. This is exactly how your Cisco MCP Agent works!\n")


if __name__ == "__main__":
    main()


