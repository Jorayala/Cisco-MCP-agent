#!/usr/bin/env python3
"""
Demo 2: Function Calling Implementation
=========================================

This script demonstrates how function calling works:
- Defining functions with schemas
- LLM selecting and calling functions
- Processing function results

Author: AI Knowledge Demo
"""

import json
import matplotlib.pyplot as plt


def explain_function_calling():
    """Explain how function calling works."""
    print("\n" + "="*60)
    print("FUNCTION CALLING FUNDAMENTALS")
    print("="*60)
    
    explanation = """
    ┌─────────────────────────────────────────────────────────────────┐
    │                    FUNCTION CALLING FLOW                         │
    ├─────────────────────────────────────────────────────────────────┤
    │                                                                  │
    │  STEP 1: Define tools with JSON schemas                         │
    │  ────────────────────────────────────                            │
    │  {                                                               │
    │    "name": "get_weather",                                        │
    │    "description": "Get weather for a city",                     │
    │    "parameters": {                                               │
    │      "type": "object",                                           │
    │      "properties": {                                             │
    │        "city": {"type": "string"}                               │
    │      },                                                          │
    │      "required": ["city"]                                        │
    │    }                                                             │
    │  }                                                               │
    │                                                                  │
    │  STEP 2: LLM receives query + tool definitions                  │
    │  ─────────────────────────────────────────────                   │
    │  User: "What's the weather in Paris?"                           │
    │  LLM sees: Available tools: [get_weather, ...]                  │
    │                                                                  │
    │  STEP 3: LLM outputs structured tool call                        │
    │  ────────────────────────────────────────                        │
    │  {                                                               │
    │    "tool": "get_weather",                                        │
    │    "arguments": {"city": "Paris"}                               │
    │  }                                                               │
    │                                                                  │
    │  STEP 4: Your code executes the function                         │
    │  ─────────────────────────────────────────                       │
    │  result = get_weather(city="Paris")                             │
    │  # Returns: {"temp": 18, "condition": "sunny"}                  │
    │                                                                  │
    │  STEP 5: Result goes back to LLM                                 │
    │  ─────────────────────────────────                               │
    │  LLM: "It's 18°C and sunny in Paris!"                           │
    │                                                                  │
    └─────────────────────────────────────────────────────────────────┘
    """
    print(explanation)


def simulate_function_calling():
    """Simulate the function calling process."""
    print("\n" + "="*60)
    print("FUNCTION CALLING SIMULATION")
    print("="*60)
    
    # Define available tools
    tools = [
        {
            "name": "get_server_metrics",
            "description": "Get current metrics for a server",
            "parameters": {
                "type": "object",
                "properties": {
                    "server_id": {"type": "string", "description": "Server ID"},
                    "metric": {"type": "string", "enum": ["cpu", "memory", "disk"]}
                },
                "required": ["server_id"]
            }
        },
        {
            "name": "restart_server",
            "description": "Restart a server (requires approval)",
            "parameters": {
                "type": "object", 
                "properties": {
                    "server_id": {"type": "string"}
                },
                "required": ["server_id"]
            }
        }
    ]
    
    print("\n📋 Available Tools:")
    for tool in tools:
        print(f"\n   {tool['name']}:")
        print(f"   Description: {tool['description']}")
        print(f"   Parameters: {list(tool['parameters']['properties'].keys())}")
    
    # Simulate user query
    user_query = "Check the CPU usage on server prod-1"
    print(f"\n\n👤 User Query: \"{user_query}\"")
    
    # Simulate LLM decision
    print("\n🧠 LLM Thinking...")
    print("   - User wants CPU metrics")
    print("   - I have 'get_server_metrics' tool")
    print("   - Required params: server_id, optional: metric")
    
    # Simulated LLM output
    tool_call = {
        "name": "get_server_metrics",
        "arguments": {
            "server_id": "prod-1",
            "metric": "cpu"
        }
    }
    
    print("\n⚡ LLM Tool Call:")
    print(f"   {json.dumps(tool_call, indent=4)}")
    
    # Simulate execution
    print("\n🔧 Executing function...")
    
    # Mock function
    def get_server_metrics(server_id, metric=None):
        return {"server_id": server_id, "cpu": 67, "memory": 54, "disk": 45}
    
    result = get_server_metrics(**tool_call["arguments"])
    print(f"   Result: {result}")
    
    # Simulate final response
    print("\n💬 LLM Final Response:")
    print(f"   \"The CPU usage on server {result['server_id']} is {result['cpu']}%.\"")
    print("   \"This is within normal operating range.\"")


def visualize_function_calling():
    """Visualize the function calling flow."""
    print("\n" + "="*60)
    print("FUNCTION CALLING VISUALIZATION")
    print("="*60)
    
    fig, ax = plt.subplots(figsize=(14, 8))
    
    # Components
    components = {
        'User': (0.1, 0.5, '#3498db'),
        'LLM': (0.35, 0.5, '#9b59b6'),
        'Function\nRouter': (0.6, 0.5, '#e74c3c'),
        'get_metrics': (0.85, 0.75, '#2ecc71'),
        'create_alert': (0.85, 0.5, '#2ecc71'),
        'restart': (0.85, 0.25, '#f39c12'),
    }
    
    # Draw components
    for name, (x, y, color) in components.items():
        if 'get_' in name or 'create' in name or 'restart' in name:
            rect = plt.Rectangle((x-0.08, y-0.08), 0.16, 0.16, 
                                 facecolor=color, edgecolor='black', zorder=5)
            ax.add_patch(rect)
        else:
            circle = plt.Circle((x, y), 0.08, color=color, zorder=5)
            ax.add_patch(circle)
        ax.text(x, y, name, ha='center', va='center', fontsize=9, 
                fontweight='bold', color='white', zorder=6)
    
    # Arrows
    arrows = [
        ((0.18, 0.5), (0.27, 0.5), 'Query'),
        ((0.43, 0.5), (0.52, 0.5), 'Tool Call'),
        ((0.68, 0.55), (0.77, 0.7), ''),
        ((0.68, 0.5), (0.77, 0.5), ''),
        ((0.68, 0.45), (0.77, 0.3), ''),
    ]
    
    for (x1, y1), (x2, y2), label in arrows:
        ax.annotate('', xy=(x2, y2), xytext=(x1, y1),
                   arrowprops=dict(arrowstyle='->', color='gray', lw=2))
        if label:
            ax.text((x1+x2)/2, y1+0.05, label, ha='center', fontsize=8)
    
    # Return arrow
    ax.annotate('', xy=(0.43, 0.42), xytext=(0.75, 0.42),
               arrowprops=dict(arrowstyle='->', color='blue', lw=2,
                              connectionstyle='arc3,rad=0.3'))
    ax.text(0.6, 0.3, 'Result', ha='center', fontsize=8, color='blue')
    
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis('off')
    ax.set_title('Function Calling Architecture\nLLM → Router → Tools → Result', fontsize=14)
    
    # Legend
    ax.text(0.5, 0.1, 
            'LLM decides WHICH tool to call and WITH WHAT arguments.\n'
            'Your code executes the actual function and returns results.',
            ha='center', fontsize=10,
            bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
    
    plt.tight_layout()
    plt.savefig('output_function_calling.png', dpi=150)
    plt.close()
    print("   ✅ Saved: output_function_calling.png")


def main():
    """Run all function calling demonstrations."""
    print("\n" + "🤖"*30)
    print("\n   FUNCTION CALLING DEMONSTRATION")
    print("   How LLMs Invoke Tools")
    print("\n" + "🤖"*30)
    
    explain_function_calling()
    simulate_function_calling()
    visualize_function_calling()
    
    print("\n" + "="*60)
    print("DEMONSTRATION COMPLETE")
    print("="*60)
    print("\n📁 Generated files:")
    print("   - output_function_calling.png")
    print("\n💡 Key takeaways:")
    print("   1. Define tools with JSON schemas")
    print("   2. LLM outputs structured tool calls")
    print("   3. Your code executes the actual functions")
    print("   4. Results flow back to LLM for final response\n")


if __name__ == "__main__":
    main()


