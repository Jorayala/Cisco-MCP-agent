"""
Custom Agent Service
====================

Service layer that orchestrates the custom agent with MCP tools.
This service:
1. Manages MCP server connection
2. Loads tools from MCP server
3. Binds tools to LLM
4. Executes the ReAct agent workflow
"""

import httpx
from langchain_openai import ChatOpenAI
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from langchain_mcp_adapters.tools import load_mcp_tools
from flows.custom_agent import build_custom_agent, format_agent_response, get_agent_execution_steps
from langchain_core.messages import HumanMessage, SystemMessage, AIMessage, ToolMessage
from services.audit_persistence import save_audit_entry
from flows.hitl_manager import hitl_manager
from services.observability import (
    agent_requests_total,
    agent_request_duration,
    tools_used_total,
    hitl_pending_gauge,
    splunk,
)
import asyncio
import builtins
import json
import logging
import os
import time


logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

# Python 3.11+ (ExceptionGroup / TaskGroup); absent on 3.10
_BASE_EXCEPTION_GROUP = getattr(builtins, "BaseExceptionGroup", None)


def _openai_httpx_verify():
    """
    SSL trust for OpenAI API calls (httpx). In Docker behind corporate SSL inspection,
    verification often fails unless you add your org CA PEM (or combined bundle).

    Env:
      OPENAI_SSL_VERIFY — set to false/0 only for lab (disables TLS verification).
      OPENAI_SSL_CA_BUNDLE — path to PEM file (mounted into the container).
      SSL_CERT_FILE — alternative to OPENAI_SSL_CA_BUNDLE (common convention).
    """
    raw = (os.getenv("OPENAI_SSL_VERIFY") or "true").strip().lower()
    if raw in ("0", "false", "no", "off"):
        logger.warning(
            "OPENAI_SSL_VERIFY is disabled — httpx verify=False for OpenAI (lab use only)"
        )
        return False
    ca = os.getenv("OPENAI_SSL_CA_BUNDLE") or os.getenv("SSL_CERT_FILE")
    if ca and os.path.isfile(ca):
        logger.info("OpenAI HTTPS client using CA bundle: %s", ca)
        return ca
    if ca:
        logger.warning("CA bundle path does not exist (ignored): %s", ca)
    return True


def _build_openai_httpx_clients() -> tuple[httpx.Client, httpx.AsyncClient]:
    verify = _openai_httpx_verify()
    timeout = httpx.Timeout(120.0, connect=60.0)
    return (
        httpx.Client(verify=verify, timeout=timeout),
        httpx.AsyncClient(verify=verify, timeout=timeout),
    )


def _flatten_exception(exc: BaseException) -> str:
    """
    Unwrap ExceptionGroup / asyncio.TaskGroup failures (Python 3.11+).
    The user-visible message otherwise is only 'unhandled errors in a TaskGroup'.
    """
    if _BASE_EXCEPTION_GROUP is not None and isinstance(exc, _BASE_EXCEPTION_GROUP):
        parts = [_flatten_exception(e) for e in exc.exceptions]
        return " | ".join(parts) if parts else str(exc)
    return f"{type(exc).__name__}: {exc}"


class CustomAgentService:
    """
    Service for managing the Custom Agent with MCP tools.
    
    This service handles:
    - MCP server initialization
    - Tool loading and binding
    - Agent workflow execution
    """
    
    def __init__(self):
        """Initialize the service."""
        self.server_parameters = None
        self.llm = None
        self.agent_graph = None
        self._initialize_llm()
    
    def _initialize_llm(self):
        """Initialize the LLM model with LangSmith tracing."""
        try:
            api_key = os.getenv("OPENAI_API_KEY")
            if not api_key:
                raise ValueError("OPENAI_API_KEY not found in environment")
            
            # Configure LangSmith tracing
            langchain_api_key = os.getenv("LANGCHAIN_API_KEY")
            langchain_tracing = os.getenv("LANGCHAIN_TRACING_V2", "false").lower() == "true"
            langchain_project = os.getenv("LANGCHAIN_PROJECT", "semana7-grupo40")
            
            if langchain_api_key and langchain_tracing:
                logger.info(f"✅ LangSmith tracing ENABLED - Project: {langchain_project}")
            else:
                logger.warning("⚠️  LangSmith tracing NOT configured (missing LANGCHAIN_API_KEY or LANGCHAIN_TRACING_V2=false)")

            http_client, http_async_client = _build_openai_httpx_clients()
            # Pass custom httpx clients so TLS trust can use corporate CA inside Docker
            try:
                self.llm = ChatOpenAI(
                    model="gpt-4o-mini",
                    temperature=0.2,
                    api_key=api_key,
                    http_client=http_client,
                    http_async_client=http_async_client,
                )
            except TypeError:
                self.llm = ChatOpenAI(
                    model="gpt-4o-mini",
                    temperature=0.2,
                    api_key=api_key,
                    http_client=http_client,
                )
            logger.info("LLM initialized successfully (OpenAI GPT-4o-mini)")
        except Exception as e:
            logger.error(f"Error initializing LLM: {str(e)}")
            raise
    
    def set_server_parameters(self, server_parameters):
        """
        Set MCP server parameters.
        
        Args:
            server_parameters: StdioServerParameters for the MCP server
        """
        self.server_parameters = server_parameters
        logger.info("MCP server parameters configured")
    
    async def _initialize_and_run_agent(self, question: str, session_id: str = None):
        """
        Initialize agent and run with MCP tools.

        This method keeps the MCP session open during the entire execution.

        Args:
            question: The user's question
            session_id: Optional session ID for HITL bypass tracking

        Returns:
            Final state from agent execution
        """
        if not self.server_parameters:
            raise ValueError("Server parameters not set. Call set_server_parameters first.")
        
        try:
            logger.info("Initializing Custom Agent with MCP tools...")
            
            # Start MCP server and create session using context managers correctly
            server_params = self.server_parameters
            
            # stdio_client returns an async context manager
            # Keep the session open during the entire agent execution
            async with stdio_client(server_params) as (read, write):
                async with ClientSession(read, write) as session:
                    # Initialize the MCP session
                    await session.initialize()
                    logger.info("MCP session initialized")
                    
                    # Load tools using langchain-mcp-adapters
                    lc_tools = await load_mcp_tools(session)
                    logger.info(f"Found {len(lc_tools)} tools from MCP server")
                    
                    # Log available tools
                    for tool in lc_tools:
                        logger.info(f"  - {tool.name}: {tool.description[:50] if tool.description else 'No description'}...")
                    
                    # Create tools dictionary
                    tools_by_name = {tool.name: tool for tool in lc_tools}
                    
                    # Bind tools to LLM
                    model_with_tools = self.llm.bind_tools(lc_tools)
                    logger.info("Tools bound to LLM successfully")
                    
                    # Build the ReAct agent graph
                    agent_graph = build_custom_agent(model_with_tools, tools_by_name)
                    logger.info("Custom Agent initialized successfully")
                    
                    # Create system prompt for the Cisco infrastructure assistant
                    system_prompt = SystemMessage(content="""You are an expert Cisco infrastructure assistant with access to ACI and Intersight management tools.

LANGUAGE RULES:
- Default response language: English
- EXCEPTION: If the user's question is in a different language, respond in that same language
- Example: Spanish question → Spanish answer, French question → French answer

CRITICAL TOOL SELECTION RULES:
1. **ALWAYS use ask_rag tool for these questions:**
   - Questions about Intersight concepts, features, or documentation
   - Questions asking "what is", "how does", "explain", "tell me about"
   - Authentication methods, configuration steps, best practices
   - Technical documentation or tutorials
   - ANY question that could be answered from Intersight documentation

2. **Use infrastructure tools (get_intersight_*, get_aci_*) for:**
   - Real-time status queries: "show me servers", "list alarms", "health score"
   - Current configuration: "what policies exist", "show tenants"
   
3. **Use creation tools (create_*) ONLY when:**
   - User explicitly requests to create/add something
   - Format: "Create tenant X", "Add server profile Y"

CRITICAL ERROR HANDLING RULES:
1. If a tool returns "DO NOT RETRY", NEVER call that tool again
2. If a tool returns "❌" (error symbol), read the message carefully:
   - If it says "DO NOT RETRY" or "contact administrator" → STOP and inform the user
   - If it says "specify correct" or "check" → You can ask the user for clarification
3. NEVER call the same tool more than 2 times in a single conversation
4. If you see authentication errors, credential errors, or configuration errors → STOP immediately

Your goal is to help users manage their Cisco infrastructure efficiently and safely.
Always explain what you're doing and provide clear, actionable information.""")
                    
                    # Create initial state with system prompt + user's question
                    initial_state = {
                        "messages": [system_prompt, HumanMessage(content=question)],
                        "session_id": session_id or "unknown",
                        "hitl_pending": False,
                        "approval_id": None,
                    }
                    
                    # Execute the agent graph WHILE THE SESSION IS STILL OPEN
                    logger.info("Executing Custom Agent workflow...")
                    final_state = await agent_graph.ainvoke(initial_state)
                    
                    return final_state
                
        except BaseException as e:
            if isinstance(e, (KeyboardInterrupt, SystemExit, asyncio.CancelledError)):
                raise
            err_text = _flatten_exception(e)
            logger.error("Error initializing agent: %s", err_text, exc_info=True)
            raise RuntimeError(err_text) from e
    
    async def ask(self, question: str, session_id: str = None) -> dict:
        """
        Process a question through the Custom Agent.

        Args:
            question (str): The user's question
            session_id (str, optional): Session ID for conversation continuity

        Returns:
            dict: Response with answer and metadata
        """
        start_time = time.perf_counter()

        try:
            logger.info(f"Processing question: {question[:100]}...")

            # Initialize agent and run (keeps session open during execution)
            final_state = await self._initialize_and_run_agent(question, session_id=session_id)

            # Extract the answer
            answer = format_agent_response(final_state)

            # Get execution steps for debugging
            steps = get_agent_execution_steps(final_state)

            # Extract tools used
            tools_used = []
            for step in steps:
                if step.get("action") == "tool_request":
                    tools_used.extend(step.get("tools", []))

            # Audit log: pair each tool call with its result
            messages = final_state.get("messages", [])
            pending: dict = {}
            for msg in messages:
                if isinstance(msg, AIMessage) and getattr(msg, "tool_calls", None):
                    for tc in msg.tool_calls:
                        pending[tc["id"]] = {"name": tc["name"], "args": tc.get("args", {})}
                elif isinstance(msg, ToolMessage):
                    call_id = getattr(msg, "tool_call_id", None)
                    call_info = pending.pop(call_id, None)
                    if call_info:
                        result_text = str(msg.content) if msg.content else ""
                        success = not result_text.startswith("Error") and "❌" not in result_text
                        save_audit_entry(
                            tool_name=call_info["name"],
                            tool_args=call_info["args"],
                            result_preview=result_text[:500],
                            user_question=question,
                            session_id=session_id,
                            success=success,
                        )

            # HITL: check if agent paused for approval
            hitl_pending = final_state.get("hitl_pending", False)
            approval_id = final_state.get("approval_id")
            approval_tool = None
            approval_args = None
            if hitl_pending and approval_id:
                req = hitl_manager.get_approval_request(approval_id)
                if req:
                    approval_tool = req.tool_name
                    approval_args = json.dumps(req.tool_args) if isinstance(req.tool_args, dict) else req.tool_args

            duration = time.perf_counter() - start_time
            unique_tools = list(set(tools_used))
            logger.info(f"Agent completed. Tools used: {unique_tools}, HITL pending: {hitl_pending}, duration: {duration:.2f}s")

            # ── Prometheus ────────────────────────────────────────────────────
            agent_requests_total.labels(status="success").inc()
            agent_request_duration.observe(duration)
            for tool in unique_tools:
                tools_used_total.labels(tool=tool).inc()
            if hitl_pending:
                hitl_pending_gauge.inc()

            # ── Splunk (fire-and-forget) ──────────────────────────────────────
            splunk.send_event("agent_request", {
                "session_id": session_id,
                "question": question[:200],
                "tools_used": unique_tools,
                "duration_ms": round(duration * 1000),
                "hitl_pending": hitl_pending,
                "status": "success",
            })

            return {
                "answer": answer,
                "tools_used": unique_tools,
                "session_id": session_id,
                "execution_steps": steps,
                "hitl_pending": hitl_pending,
                "approval_id": approval_id,
                "approval_tool": approval_tool,
                "approval_args": approval_args,
            }

        except BaseException as e:
            if isinstance(e, (KeyboardInterrupt, SystemExit, asyncio.CancelledError)):
                raise
            duration = time.perf_counter() - start_time
            err_text = _flatten_exception(e)
            logger.error("Error processing question: %s", err_text, exc_info=True)

            # ── Prometheus ────────────────────────────────────────────────────
            agent_requests_total.labels(status="error").inc()
            agent_request_duration.observe(duration)

            # ── Splunk ────────────────────────────────────────────────────────
            splunk.send_event("agent_error", {
                "session_id": session_id,
                "question": question[:200],
                "tools_used": [],  # Splunk dashboards: same schema as agent_request (array field)
                "error": err_text,
                "duration_ms": round(duration * 1000),
                "status": "error",
            })

            return {
                "answer": f"Error: {err_text}",
                "tools_used": [],
                "session_id": session_id,
                "execution_steps": [],
            }


# Singleton instance
CUSTOM_AGENT_SERVICE = CustomAgentService()

