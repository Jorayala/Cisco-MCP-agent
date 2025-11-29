"""
Custom Agent ReAct Workflow
============================

This module implements a ReAct (Reasoning + Acting) agent using LangGraph.
The agent can dynamically decide which tools to use based on the user's question.

REACT PATTERN:
1. Reason: LLM analyzes the question and decides what to do
2. Act: Execute selected tools
3. Observe: Review tool results
4. Repeat: Continue until answer is complete

WORKFLOW:
┌─────────┐
│  Start  │
└────┬────┘
     │
     ▼
┌─────────────┐
│ llm_node    │ ◄──┐ (ReAct cycle)
│ (Reasoning) │    │
└──┬──────┬───┘    │
   │      │        │
   │   [tools]     │
   │      │        │
   │      ▼        │
   │  ┌─────────┐ │
   │  │tools_node│─┘
   │  └─────────┘
   │
[no tools]
   │
   ▼
┌──────┐
│ END  │
└──────┘
"""

from typing import Annotated, Sequence, TypedDict, Literal
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, ToolMessage
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode
from langgraph.graph.message import add_messages
import logging


logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)


# ===============================================================================
# STATE DEFINITION
# ===============================================================================

class AgentState(TypedDict):
    """
    State of the ReAct agent.
    
    The state tracks the conversation history (messages) throughout the agent's
    reasoning and action cycle.
    """
    messages: Annotated[Sequence[BaseMessage], add_messages]


# ===============================================================================
# NODE FUNCTIONS
# ===============================================================================

def create_llm_node(model):
    """
    Creates the LLM reasoning node.
    
    This node is where the LLM:
    1. Analyzes the current state (messages)
    2. Decides whether to use tools or answer directly
    3. If using tools, specifies which ones and with what arguments
    
    Args:
        model: The LLM model with tools bound
    
    Returns:
        function: The llm node function
    """
    def llm_node(state: AgentState) -> dict:
        """
        LLM node that reasons about what to do next.
        
        Args:
            state (AgentState): Current state with message history
        
        Returns:
            dict: Updated state with LLM's response
        """
        messages = state["messages"]
        logger.info(f"LLM Node - Processing {len(messages)} messages")
        
        # Invoke the LLM with the current conversation
        response = model.invoke(messages)
        
        logger.info(f"LLM Response type: {type(response)}")
        if hasattr(response, 'tool_calls') and response.tool_calls:
            logger.info(f"LLM requested {len(response.tool_calls)} tool calls")
            for tc in response.tool_calls:
                logger.info(f"  - Tool: {tc['name']} with args: {tc['args']}")
        else:
            logger.info("LLM provided direct answer (no tool calls)")
        
        # Return the response to be added to messages
        return {"messages": [response]}
    
    return llm_node


def should_continue(state: AgentState) -> Literal["tools", "end"]:
    """
    Routing function that decides whether to continue using tools or end.
    
    This is the key decision point in the ReAct cycle:
    - If the last message has tool_calls → route to "tools" node
    - Otherwise → route to "end" (agent is done)
    
    Args:
        state (AgentState): Current state
    
    Returns:
        str: Either "tools" or "end"
    """
    messages = state["messages"]
    last_message = messages[-1]
    
    # Check if the LLM wants to use tools
    if hasattr(last_message, 'tool_calls') and last_message.tool_calls:
        logger.info(f"Routing to tools (found {len(last_message.tool_calls)} tool calls)")
        return "tools"
    else:
        logger.info("Routing to end (no tool calls)")
        return "end"


# ===============================================================================
# GRAPH BUILDER
# ===============================================================================

def build_custom_agent(model, tools_by_name: dict):
    """
    Build the ReAct agent graph.
    
    This function constructs the complete LangGraph workflow for the ReAct agent.
    The graph has two nodes and one conditional edge:
    
    Nodes:
    - llm: Where reasoning happens
    - tools: Where tool execution happens (built-in ToolNode)
    
    Edges:
    - START → llm (always start with reasoning)
    - llm → [conditional] → tools or END
    - tools → llm (after using tools, reason again)
    
    Args:
        model: The LLM model with tools already bound via bind_tools()
        tools_by_name: Dictionary mapping tool names to tool functions
    
    Returns:
        CompiledGraph: The compiled graph ready to execute
    """
    logger.info("Building Custom Agent ReAct graph")
    logger.info(f"Available tools: {list(tools_by_name.keys())}")
    
    # Create the graph with AgentState
    workflow = StateGraph(AgentState)
    
    # Create the LLM node
    llm_node = create_llm_node(model)
    
    # Create the tools node (LangGraph's built-in)
    # This node automatically executes tool calls from the LLM
    tools_node = ToolNode(list(tools_by_name.values()))
    
    # Add nodes to the graph
    workflow.add_node("llm", llm_node)
    workflow.add_node("tools", tools_node)
    
    # Set entry point
    workflow.set_entry_point("llm")
    
    # Add conditional edge from llm
    # This edge routes based on whether tools are needed
    workflow.add_conditional_edges(
        "llm",
        should_continue,
        {
            "tools": "tools",  # If tools needed, go to tools node
            "end": END         # If done, finish
        }
    )
    
    # Add edge from tools back to llm
    # After executing tools, the agent reasons about the results
    workflow.add_edge("tools", "llm")
    
    # Compile the graph
    compiled_graph = workflow.compile()
    
    logger.info("Custom Agent graph compiled successfully")
    
    return compiled_graph


# ===============================================================================
# HELPER FUNCTIONS
# ===============================================================================

def format_agent_response(final_state: dict) -> str:
    """
    Extract the final answer from the agent's state.
    
    Args:
        final_state (dict): The final state after graph execution
    
    Returns:
        str: The agent's final answer
    """
    messages = final_state.get("messages", [])
    
    if not messages:
        return "No response generated."
    
    # The last message should be the final answer
    last_message = messages[-1]
    
    if isinstance(last_message, AIMessage):
        return last_message.content
    
    return str(last_message.content if hasattr(last_message, 'content') else last_message)


def get_agent_execution_steps(final_state: dict) -> list:
    """
    Extract the execution steps from the agent's conversation.
    
    Useful for debugging and understanding what the agent did.
    
    Args:
        final_state (dict): The final state after graph execution
    
    Returns:
        list: List of execution steps with details
    """
    messages = final_state.get("messages", [])
    steps = []
    
    for i, msg in enumerate(messages):
        step = {
            "index": i,
            "type": type(msg).__name__,
        }
        
        if isinstance(msg, HumanMessage):
            step["content"] = msg.content[:100]  # Truncate for readability
        elif isinstance(msg, AIMessage):
            if hasattr(msg, 'tool_calls') and msg.tool_calls:
                step["action"] = "tool_request"
                step["tools"] = [tc['name'] for tc in msg.tool_calls]
            else:
                step["action"] = "response"
                step["content"] = msg.content[:100]
        elif isinstance(msg, ToolMessage):
            step["action"] = "tool_result"
            step["tool"] = getattr(msg, 'name', 'unknown')
        
        steps.append(step)
    
    return steps




