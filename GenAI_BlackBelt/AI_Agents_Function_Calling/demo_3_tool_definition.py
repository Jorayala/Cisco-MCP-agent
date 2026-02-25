#!/usr/bin/env python3
"""
Demo 3: Tool Definition Best Practices
========================================

This script demonstrates how to define tools effectively:
- Good vs bad tool definitions
- Parameter schemas
- Description best practices

Author: AI Knowledge Demo
"""

import json


def show_tool_structure():
    """Show the structure of a well-defined tool."""
    print("\n" + "="*60)
    print("TOOL DEFINITION STRUCTURE")
    print("="*60)
    
    tool_example = {
        "type": "function",
        "function": {
            "name": "get_server_metrics",
            "description": """
                Retrieve current performance metrics for a specified server.
                
                Returns CPU, memory, and disk utilization percentages.
                Metrics are averaged over the last 5 minutes.
                
                Use this when users ask about:
                - Server performance
                - Resource utilization
                - Health checks
            """.strip(),
            "parameters": {
                "type": "object",
                "properties": {
                    "server_id": {
                        "type": "string",
                        "description": "The unique server identifier (e.g., 'prod-web-1')"
                    },
                    "metrics": {
                        "type": "array",
                        "items": {"type": "string", "enum": ["cpu", "memory", "disk", "network"]},
                        "description": "List of metrics to retrieve. Default: all metrics",
                        "default": ["cpu", "memory", "disk"]
                    },
                    "time_range": {
                        "type": "string",
                        "enum": ["5m", "1h", "24h"],
                        "description": "Time range for averaging. Default: 5m",
                        "default": "5m"
                    }
                },
                "required": ["server_id"]
            }
        }
    }
    
    print("\n📋 Well-Defined Tool:")
    print(json.dumps(tool_example, indent=2))


def good_vs_bad_definitions():
    """Compare good vs bad tool definitions."""
    print("\n" + "="*60)
    print("GOOD vs BAD TOOL DEFINITIONS")
    print("="*60)
    
    comparisons = """
    ┌─────────────────────────────────────────────────────────────────┐
    │                TOOL DEFINITION COMPARISON                        │
    ├─────────────────────────────────────────────────────────────────┤
    │                                                                  │
    │  ❌ BAD: Vague name and description                             │
    │  ─────────────────────────────────                               │
    │  {                                                               │
    │    "name": "do_thing",                                           │
    │    "description": "Does something useful"                       │
    │  }                                                               │
    │                                                                  │
    │  ✅ GOOD: Specific and clear                                     │
    │  ──────────────────────────────                                  │
    │  {                                                               │
    │    "name": "get_cpu_utilization",                               │
    │    "description": "Returns current CPU usage percentage for     │
    │                    a server. Values range from 0-100."          │
    │  }                                                               │
    │                                                                  │
    │  ═══════════════════════════════════════════════════════════════│
    │                                                                  │
    │  ❌ BAD: No type constraints                                     │
    │  ─────────────────────────────                                   │
    │  "parameters": {                                                 │
    │    "value": {}                                                   │
    │  }                                                               │
    │                                                                  │
    │  ✅ GOOD: Specific types and constraints                         │
    │  ──────────────────────────────────────                          │
    │  "parameters": {                                                 │
    │    "threshold": {                                                │
    │      "type": "number",                                           │
    │      "minimum": 0,                                               │
    │      "maximum": 100,                                             │
    │      "description": "Alert threshold percentage (0-100)"        │
    │    }                                                             │
    │  }                                                               │
    │                                                                  │
    │  ═══════════════════════════════════════════════════════════════│
    │                                                                  │
    │  ❌ BAD: No examples or context                                  │
    │  ───────────────────────────────                                 │
    │  "description": "Creates an alert"                              │
    │                                                                  │
    │  ✅ GOOD: With examples and use cases                            │
    │  ────────────────────────────────────                            │
    │  "description": "Creates a monitoring alert for a metric.       │
    │                                                                  │
    │                  Examples:                                       │
    │                  - create_alert(metric='cpu', threshold=80)     │
    │                  - create_alert(metric='memory', threshold=90)  │
    │                                                                  │
    │                  Use when user wants to be notified about       │
    │                  resource thresholds."                           │
    │                                                                  │
    └─────────────────────────────────────────────────────────────────┘
    """
    print(comparisons)


def cisco_agent_tools():
    """Show tools used in the Cisco MCP Agent."""
    print("\n" + "="*60)
    print("YOUR CISCO MCP AGENT TOOLS")
    print("="*60)
    
    tools = [
        {
            "name": "get_intersight_metrics",
            "description": "Get real-time metrics from Cisco Intersight",
            "parameters": ["server_id", "metric_type", "time_range"],
            "example": "get_intersight_metrics('prod-1', 'cpu', '1h')"
        },
        {
            "name": "create_forecast",
            "description": "Generate predictions using Cisco Time Series Model",
            "parameters": ["metric", "horizon_days", "confidence_level"],
            "example": "create_forecast('cpu', 7, 0.95)"
        },
        {
            "name": "list_servers",
            "description": "List available servers from Intersight",
            "parameters": ["filter", "limit"],
            "example": "list_servers(filter='production', limit=10)"
        },
        {
            "name": "create_alert",
            "description": "Create a monitoring alert (requires approval)",
            "parameters": ["metric", "threshold", "server_id"],
            "example": "create_alert('cpu', 85, 'prod-1')"
        }
    ]
    
    print("\n📋 Tools in Your Agent:")
    
    for tool in tools:
        print(f"\n   🔧 {tool['name']}")
        print(f"      Description: {tool['description']}")
        print(f"      Parameters: {tool['parameters']}")
        print(f"      Example: {tool['example']}")
    
    print("\n   💡 These tools connect to:")
    print("      • Cisco Intersight API (metrics, servers)")
    print("      • Cisco Time Series Model (forecasting)")
    print("      • Alert management system")


def main():
    """Run all tool definition demonstrations."""
    print("\n" + "🤖"*30)
    print("\n   TOOL DEFINITION DEMONSTRATION")
    print("   Best Practices for Function Schemas")
    print("\n" + "🤖"*30)
    
    show_tool_structure()
    good_vs_bad_definitions()
    cisco_agent_tools()
    
    print("\n" + "="*60)
    print("DEMONSTRATION COMPLETE")
    print("="*60)
    print("\n💡 Key takeaways:")
    print("   1. Use clear, specific names and descriptions")
    print("   2. Define proper types and constraints")
    print("   3. Include examples in descriptions")
    print("   4. Mark required vs optional parameters\n")


if __name__ == "__main__":
    main()


