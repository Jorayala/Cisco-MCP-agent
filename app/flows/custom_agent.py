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

from typing import Annotated, Sequence, TypedDict, Literal, Optional
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, ToolMessage
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode
from langgraph.graph.message import add_messages
from flows.hitl_manager import hitl_manager, ApprovalStatus
import json
import logging


logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)


# ===============================================================================
# STATE DEFINITION
# ===============================================================================

class AgentState(TypedDict):
    """
    State of the ReAct agent.
    Tracks messages + HITL metadata for human-approval pauses.
    """
    messages: Annotated[Sequence[BaseMessage], add_messages]
    session_id: str
    hitl_pending: bool
    approval_id: Optional[str]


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


def should_continue(state: AgentState) -> Literal["tools", "hitl", "end"]:
    """
    Routing function: tools → hitl (if critical & unapproved) → end.
    """
    messages = state["messages"]
    last_message = messages[-1]

    if hasattr(last_message, 'tool_calls') and last_message.tool_calls:
        session_id = state.get("session_id", "unknown")
        for tc in last_message.tool_calls:
            if hitl_manager.is_critical_tool(tc["name"]):
                # Bypass HITL if already approved for this session
                already_approved = any(
                    req.tool_name == tc["name"]
                    and req.status == ApprovalStatus.APPROVED
                    and req.session_id == session_id
                    for req in hitl_manager._approvals.values()
                )
                if not already_approved:
                    logger.warning(f"🚨 Critical tool '{tc['name']}' → HITL required")
                    return "hitl"
        logger.info(f"Routing to tools ({len(last_message.tool_calls)} calls)")
        return "tools"

    logger.info("Routing to end (no tool calls)")
    return "end"


def create_hitl_node():
    """
    HITL pause node: creates approval requests for critical tools and
    injects ToolMessages that the LLM will use to explain the pause to the user.
    """
    def hitl_node(state: AgentState) -> dict:
        last = state["messages"][-1]
        session_id = state.get("session_id", "unknown")

        user_question = ""
        for msg in state["messages"]:
            if isinstance(msg, HumanMessage):
                user_question = str(msg.content)
                break

        tool_messages = []
        first_approval_id: Optional[str] = None

        for tc in last.tool_calls:
            if hitl_manager.is_critical_tool(tc["name"]):
                approval = hitl_manager.create_approval_request(
                    tool_name=tc["name"],
                    tool_args=tc.get("args", {}),
                    session_id=session_id,
                    user_question=user_question,
                )
                if first_approval_id is None:
                    first_approval_id = approval.id

                args_preview = json.dumps(tc.get("args", {}), indent=2)
                tool_messages.append(ToolMessage(
                    content=(
                        f"⏳ CRITICAL ACTION PENDING APPROVAL\n"
                        f"Tool: {tc['name']}\n"
                        f"Arguments:\n{args_preview}\n"
                        f"Approval ID: {approval.id}\n"
                        f"Status: PENDING — A human must approve before this action executes."
                    ),
                    tool_call_id=tc["id"],
                    name=tc["name"],
                ))

        return {
            "messages": tool_messages,
            "hitl_pending": True,
            "approval_id": first_approval_id,
        }

    return hitl_node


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
    tools_node = ToolNode(list(tools_by_name.values()))

    # Add nodes
    workflow.add_node("llm", llm_node)
    workflow.add_node("tools", tools_node)
    workflow.add_node("hitl", create_hitl_node())

    # Entry point
    workflow.set_entry_point("llm")

    # Conditional routing: tools / hitl / end
    workflow.add_conditional_edges(
        "llm",
        should_continue,
        {
            "tools": "tools",
            "hitl": "hitl",
            "end": END,
        }
    )

    # After tools → reason again
    workflow.add_edge("tools", "llm")

    # After hitl → let LLM explain the pause to the user, then end
    workflow.add_edge("hitl", "llm")
    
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




