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

from langchain_openai import ChatOpenAI
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from langchain_mcp_adapters.tools import load_mcp_tools
from flows.custom_agent import build_custom_agent, format_agent_response, get_agent_execution_steps
from langchain_core.messages import HumanMessage, SystemMessage
import logging
import os


logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)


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
            
            self.llm = ChatOpenAI(
                model="gpt-4o-mini",
                temperature=0.2,
                api_key=api_key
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
    
    async def _initialize_and_run_agent(self, question: str):
        """
        Initialize agent and run with MCP tools.
        
        This method keeps the MCP session open during the entire execution.
        
        Args:
            question: The user's question
            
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
                    
                    # Create system prompt for error handling
                    system_prompt = SystemMessage(content="""You are a Cisco infrastructure assistant with access to ACI and Intersight tools.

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
Always explain what you're doing and why.""")
                    
                    # Create initial state with system prompt + user's question
                    initial_state = {
                        "messages": [system_prompt, HumanMessage(content=question)]
                    }
                    
                    # Execute the agent graph WHILE THE SESSION IS STILL OPEN
                    logger.info("Executing Custom Agent workflow...")
                    final_state = await agent_graph.ainvoke(initial_state)
                    
                    return final_state
                
        except Exception as e:
            logger.error(f"Error initializing agent: {str(e)}")
            raise
    
    async def ask(self, question: str, session_id: str = None) -> dict:
        """
        Process a question through the Custom Agent.
        
        Args:
            question (str): The user's question
            session_id (str, optional): Session ID for conversation continuity
        
        Returns:
            dict: Response with answer and metadata
        """
        try:
            logger.info(f"Processing question: {question[:100]}...")
            
            # Initialize agent and run (keeps session open during execution)
            final_state = await self._initialize_and_run_agent(question)
            
            # Extract the answer
            answer = format_agent_response(final_state)
            
            # Get execution steps for debugging
            steps = get_agent_execution_steps(final_state)
            
            # Extract tools used
            tools_used = []
            for step in steps:
                if step.get("action") == "tool_request":
                    tools_used.extend(step.get("tools", []))
            
            logger.info(f"Agent completed. Tools used: {tools_used}")
            
            return {
                "answer": answer,
                "tools_used": list(set(tools_used)),  # Remove duplicates
                "session_id": session_id,
                "execution_steps": steps
            }
            
        except Exception as e:
            logger.error(f"Error processing question: {str(e)}")
            return {
                "answer": f"Error: {str(e)}",
                "tools_used": [],
                "session_id": session_id,
                "execution_steps": []
            }


# Singleton instance
CUSTOM_AGENT_SERVICE = CustomAgentService()

