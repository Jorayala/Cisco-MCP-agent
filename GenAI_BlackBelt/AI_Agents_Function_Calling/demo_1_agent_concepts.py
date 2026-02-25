#!/usr/bin/env python3
"""
Demo 1: AI Agent Concepts
==========================

This script demonstrates core AI agent concepts:
- What makes an agent different from a chatbot
- The ReAct (Reasoning + Acting) pattern
- Agent decision-making loop

Author: AI Knowledge Demo
"""

import matplotlib.pyplot as plt


def explain_agent_concepts():
    """Explain what makes an AI Agent."""
    print("\n" + "="*60)
    print("WHAT IS AN AI AGENT?")
    print("="*60)
    
    explanation = """
    ┌─────────────────────────────────────────────────────────────────┐
    │                    CHATBOT vs AI AGENT                           │
    ├─────────────────────────────────────────────────────────────────┤
    │                                                                  │
    │  TRADITIONAL CHATBOT:                                            │
    │  ─────────────────────                                           │
    │  User: "What's the temperature?"                                │
    │  Bot:  "I'm sorry, I don't have access to weather data."        │
    │                                                                  │
    │  Key limitation: Can only generate text from training data      │
    │                                                                  │
    │  ─────────────────────────────────────────────────────────────  │
    │                                                                  │
    │  AI AGENT:                                                       │
    │  ─────────                                                       │
    │  User: "What's the temperature?"                                │
    │                                                                  │
    │  Agent THINKS: "I need real-time weather. I have a weather      │
    │                 tool. I should call it."                         │
    │                                                                  │
    │  Agent ACTS: get_weather(location="user_location")              │
    │                                                                  │
    │  Agent OBSERVES: {"temperature": 22, "unit": "celsius"}         │
    │                                                                  │
    │  Agent RESPONDS: "It's currently 22°C."                         │
    │                                                                  │
    │  Key capability: Can REASON, ACT, and OBSERVE                    │
    │                                                                  │
    └─────────────────────────────────────────────────────────────────┘
    """
    print(explanation)


def demonstrate_react_pattern():
    """Demonstrate the ReAct pattern step by step."""
    print("\n" + "="*60)
    print("THE ReAct PATTERN")
    print("="*60)
    
    print("""
    ReAct = Reasoning + Acting
    
    The agent interleaves THINKING with DOING.
    """)
    
    # Simulated ReAct trace
    react_trace = [
        ("USER", "Is my web server healthy? If not, what should I do?"),
        ("THOUGHT", "I need to check server health metrics. I'll call get_metrics."),
        ("ACTION", "get_server_metrics(server_id='web-1', metrics=['cpu','memory','disk'])"),
        ("OBSERVATION", "{'cpu': 92%, 'memory': 78%, 'disk': 45%}"),
        ("THOUGHT", "CPU is very high at 92%. Memory is elevated. Disk is fine. I should investigate CPU."),
        ("ACTION", "get_top_processes(server_id='web-1', sort_by='cpu')"),
        ("OBSERVATION", "[{'name': 'apache', 'cpu': 85%}, {'name': 'mysql', 'cpu': 5%}]"),
        ("THOUGHT", "Apache is using 85% CPU. This is likely causing the issue. I have enough info to respond."),
        ("RESPONSE", "Your web server has a health issue:\n\n⚠️ CPU: 92% (Critical)\n"
                     "The Apache process is consuming 85% CPU.\n\n"
                     "Recommended actions:\n"
                     "1. Check Apache error logs for issues\n"
                     "2. Look for traffic spikes\n"
                     "3. Consider restarting Apache if it's stuck"),
    ]
    
    print("\n   📋 ReAct Trace:")
    print("   " + "-"*55)
    
    for step_type, content in react_trace:
        icon = {
            "USER": "👤",
            "THOUGHT": "🧠",
            "ACTION": "⚡",
            "OBSERVATION": "👁️",
            "RESPONSE": "💬"
        }.get(step_type, "•")
        
        print(f"\n   {icon} [{step_type}]")
        for line in content.split('\n'):
            print(f"      {line}")
    
    print("\n   " + "-"*55)
    print("\n   Key insight: The agent THINKS between each ACTION,")
    print("   adapting its plan based on OBSERVATIONS.")


def visualize_agent_loop():
    """Visualize the agent decision loop."""
    print("\n" + "="*60)
    print("AGENT DECISION LOOP")
    print("="*60)
    
    fig, ax = plt.subplots(figsize=(12, 8))
    
    # Node positions (circular layout)
    import numpy as np
    nodes = {
        'Input': (0.2, 0.5),
        'Think': (0.4, 0.8),
        'Decide': (0.6, 0.8),
        'Act': (0.8, 0.5),
        'Observe': (0.6, 0.2),
        'Output': (0.4, 0.2),
    }
    
    # Draw nodes
    colors = {
        'Input': '#3498db',
        'Think': '#9b59b6',
        'Decide': '#e74c3c',
        'Act': '#2ecc71',
        'Observe': '#f39c12',
        'Output': '#1abc9c',
    }
    
    for name, (x, y) in nodes.items():
        circle = plt.Circle((x, y), 0.08, color=colors[name], zorder=5)
        ax.add_patch(circle)
        ax.text(x, y, name, ha='center', va='center', 
                fontsize=10, fontweight='bold', color='white', zorder=6)
    
    # Draw edges with arrows
    edges = [
        ('Input', 'Think'),
        ('Think', 'Decide'),
        ('Decide', 'Act'),
        ('Act', 'Observe'),
        ('Observe', 'Think'),  # Loop back
        ('Decide', 'Output'),  # Exit condition
    ]
    
    for start, end in edges:
        x1, y1 = nodes[start]
        x2, y2 = nodes[end]
        
        # Adjust for circle radius
        dx, dy = x2 - x1, y2 - y1
        dist = np.sqrt(dx**2 + dy**2)
        x1 += 0.08 * dx / dist
        y1 += 0.08 * dy / dist
        x2 -= 0.08 * dx / dist
        y2 -= 0.08 * dy / dist
        
        color = 'gray' if end != 'Output' else 'green'
        style = '-' if end != 'Think' else '--'
        
        ax.annotate('', xy=(x2, y2), xytext=(x1, y1),
                   arrowprops=dict(arrowstyle='->', color=color, lw=2,
                                  linestyle=style))
    
    # Labels
    ax.text(0.5, 0.6, 'Tool Call', ha='center', fontsize=9)
    ax.text(0.7, 0.35, 'Result', ha='center', fontsize=9)
    ax.text(0.45, 0.35, 'No more\ntools', ha='center', fontsize=9, color='green')
    ax.text(0.55, 0.9, 'Has tool\ncall?', ha='center', fontsize=9)
    
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.set_aspect('equal')
    ax.axis('off')
    ax.set_title('AI Agent Decision Loop\n(ReAct Pattern)', fontsize=14)
    
    plt.tight_layout()
    plt.savefig('output_agent_loop.png', dpi=150)
    plt.close()
    print("   ✅ Saved: output_agent_loop.png")


def agent_capabilities():
    """List key agent capabilities."""
    print("\n" + "="*60)
    print("AGENT CAPABILITIES")
    print("="*60)
    
    capabilities = """
    ┌─────────────────────────────────────────────────────────────────┐
    │                  AI AGENT CAPABILITIES                           │
    ├─────────────────────────────────────────────────────────────────┤
    │                                                                  │
    │  1. REASONING                                                    │
    │     • Analyze user intent                                        │
    │     • Break down complex problems                                │
    │     • Plan multi-step solutions                                  │
    │                                                                  │
    │  2. TOOL USE                                                     │
    │     • Call APIs and functions                                    │
    │     • Query databases                                            │
    │     • Execute code                                               │
    │                                                                  │
    │  3. MEMORY                                                       │
    │     • Remember conversation context                              │
    │     • Track state across interactions                            │
    │     • Learn from past actions                                    │
    │                                                                  │
    │  4. AUTONOMY                                                     │
    │     • Make decisions independently                               │
    │     • Choose appropriate tools                                   │
    │     • Adapt to unexpected situations                             │
    │                                                                  │
    │  5. GOAL-ORIENTATION                                             │
    │     • Work toward specific objectives                            │
    │     • Measure progress                                           │
    │     • Know when task is complete                                 │
    │                                                                  │
    │  YOUR CISCO AGENT DEMONSTRATES ALL OF THESE!                     │
    │                                                                  │
    └─────────────────────────────────────────────────────────────────┘
    """
    print(capabilities)


def main():
    """Run all agent concept demonstrations."""
    print("\n" + "🤖"*30)
    print("\n   AI AGENT CONCEPTS DEMONSTRATION")
    print("   Understanding Autonomous AI")
    print("\n" + "🤖"*30)
    
    explain_agent_concepts()
    demonstrate_react_pattern()
    visualize_agent_loop()
    agent_capabilities()
    
    print("\n" + "="*60)
    print("DEMONSTRATION COMPLETE")
    print("="*60)
    print("\n📁 Generated files:")
    print("   - output_agent_loop.png")
    print("\n💡 Key takeaways:")
    print("   1. Agents ACT on the world, not just generate text")
    print("   2. ReAct: Reasoning interleaved with Acting")
    print("   3. Agents loop: Think → Act → Observe → Repeat")
    print("   4. Your Cisco MCP Agent is a real-world example!\n")


if __name__ == "__main__":
    main()


