#!/usr/bin/env python3
"""
Demo 4: Complete Agent Loop Simulation
========================================

This script simulates a complete agent loop showing:
- State management
- Tool execution
- Decision making
- Loop termination

Author: AI Knowledge Demo
"""

import json
from dataclasses import dataclass, field
from typing import Optional
import matplotlib.pyplot as plt


@dataclass
class AgentState:
    """State maintained across the agent loop."""
    messages: list = field(default_factory=list)
    current_step: int = 0
    max_steps: int = 10
    completed: bool = False


class SimulatedLLM:
    """Simulates LLM behavior for demonstration."""
    
    def __init__(self):
        self.call_count = 0
        
        # Pre-defined responses for demo
        self.responses = [
            {
                "thought": "User wants to check server health. I'll get metrics first.",
                "tool_call": {
                    "name": "get_server_metrics",
                    "arguments": {"server_id": "web-prod-1"}
                }
            },
            {
                "thought": "CPU is high at 82%. I should forecast to see if it gets worse.",
                "tool_call": {
                    "name": "create_forecast",
                    "arguments": {"metric": "cpu", "days": 7}
                }
            },
            {
                "thought": "Forecast shows CPU will reach 95%. I have enough info to respond.",
                "response": "Your server web-prod-1 has elevated CPU at 82%.\n"
                           "Forecast shows it will reach 95% in 7 days.\n"
                           "Recommendation: Plan for scaling or optimization."
            }
        ]
    
    def invoke(self, messages):
        """Simulate LLM invocation."""
        if self.call_count < len(self.responses):
            response = self.responses[self.call_count]
            self.call_count += 1
            return response
        return {"response": "Task completed."}


class SimulatedTools:
    """Simulates tool execution."""
    
    @staticmethod
    def execute(tool_call):
        """Execute a tool and return result."""
        name = tool_call["name"]
        args = tool_call["arguments"]
        
        if name == "get_server_metrics":
            return {
                "server_id": args["server_id"],
                "cpu": 82,
                "memory": 65,
                "disk": 45,
                "status": "running"
            }
        elif name == "create_forecast":
            return {
                "metric": args["metric"],
                "forecast": [82, 85, 88, 91, 93, 94, 95],
                "trend": "increasing",
                "confidence": 0.89
            }
        else:
            return {"error": f"Unknown tool: {name}"}


def run_agent_loop():
    """Run a complete agent loop simulation."""
    print("\n" + "="*60)
    print("AGENT LOOP SIMULATION")
    print("="*60)
    
    # Initialize
    state = AgentState()
    llm = SimulatedLLM()
    tools = SimulatedTools()
    
    # User input
    user_message = "Is my web server healthy? Should I be worried?"
    state.messages.append({"role": "user", "content": user_message})
    
    print(f"\n👤 User: {user_message}")
    print("\n" + "-"*55)
    print("AGENT LOOP START")
    print("-"*55)
    
    loop_trace = []
    
    # Agent loop
    while not state.completed and state.current_step < state.max_steps:
        state.current_step += 1
        print(f"\n📍 Step {state.current_step}")
        
        # Call LLM
        response = llm.invoke(state.messages)
        
        # Check if thought
        if "thought" in response:
            print(f"   🧠 Thought: {response['thought']}")
            loop_trace.append(("THINK", response["thought"]))
        
        # Check if tool call
        if "tool_call" in response:
            tool_call = response["tool_call"]
            print(f"   ⚡ Action: {tool_call['name']}({tool_call['arguments']})")
            loop_trace.append(("ACT", f"{tool_call['name']}"))
            
            # Execute tool
            result = tools.execute(tool_call)
            print(f"   👁️ Observation: {json.dumps(result)}")
            loop_trace.append(("OBSERVE", str(result)[:50] + "..."))
            
            # Add to messages
            state.messages.append({"role": "tool", "content": json.dumps(result)})
        
        # Check if final response
        if "response" in response:
            print(f"\n   💬 Response:")
            for line in response["response"].split("\n"):
                print(f"      {line}")
            loop_trace.append(("RESPOND", response["response"][:50] + "..."))
            state.completed = True
    
    print("\n" + "-"*55)
    print(f"LOOP COMPLETE ({state.current_step} steps)")
    print("-"*55)
    
    return loop_trace


def visualize_loop_trace(trace):
    """Visualize the agent loop trace."""
    print("\n" + "="*60)
    print("LOOP VISUALIZATION")
    print("="*60)
    
    fig, ax = plt.subplots(figsize=(14, 8))
    
    colors = {
        "THINK": "#9b59b6",
        "ACT": "#2ecc71",
        "OBSERVE": "#f39c12",
        "RESPOND": "#3498db"
    }
    
    y_positions = list(range(len(trace), 0, -1))
    
    for i, ((step_type, content), y) in enumerate(zip(trace, y_positions)):
        # Draw node
        color = colors.get(step_type, "gray")
        rect = plt.Rectangle((0.1, y - 0.3), 0.12, 0.6, 
                             facecolor=color, edgecolor='black', zorder=5)
        ax.add_patch(rect)
        ax.text(0.16, y, step_type, ha='center', va='center', 
                fontsize=9, fontweight='bold', color='white', rotation=90)
        
        # Draw content
        display_content = content[:60] + "..." if len(content) > 60 else content
        ax.text(0.25, y, display_content, ha='left', va='center', fontsize=10)
        
        # Draw arrow to next
        if i < len(trace) - 1:
            ax.annotate('', xy=(0.16, y - 0.5), xytext=(0.16, y - 0.7),
                       arrowprops=dict(arrowstyle='->', color='gray', lw=2))
    
    ax.set_xlim(0, 1)
    ax.set_ylim(0, len(trace) + 1)
    ax.axis('off')
    ax.set_title('Agent Loop Execution Trace', fontsize=14)
    
    # Legend
    legend_y = 0.5
    for step_type, color in colors.items():
        ax.add_patch(plt.Rectangle((0.75, legend_y, 0.03, 0.2), 
                                   facecolor=color, edgecolor='black'))
        ax.text(0.79, legend_y + 0.1, step_type, fontsize=9, va='center')
        legend_y += 0.3
    
    plt.tight_layout()
    plt.savefig('output_agent_trace.png', dpi=150)
    plt.close()
    print("   ✅ Saved: output_agent_trace.png")


def main():
    """Run the agent loop simulation."""
    print("\n" + "🤖"*30)
    print("\n   AGENT LOOP DEMONSTRATION")
    print("   Complete Execution Simulation")
    print("\n" + "🤖"*30)
    
    trace = run_agent_loop()
    visualize_loop_trace(trace)
    
    print("\n" + "="*60)
    print("DEMONSTRATION COMPLETE")
    print("="*60)
    print("\n📁 Generated files:")
    print("   - output_agent_trace.png")
    print("\n💡 Key takeaways:")
    print("   1. Agent loops: Think → Act → Observe → Repeat")
    print("   2. State persists across iterations")
    print("   3. Loop ends when agent generates final response")
    print("   4. This is exactly how your Cisco agent works!\n")


if __name__ == "__main__":
    main()


