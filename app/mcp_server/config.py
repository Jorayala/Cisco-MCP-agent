"""
MCP Server Configuration
=========================

Utility functions for MCP server parameter configuration.
"""

from mcp import StdioServerParameters
import os


def get_server_parameters(server_path: str) -> StdioServerParameters:
    """
    Get StdioServerParameters for an MCP server.
    
    Args:
        server_path (str): Path to the MCP server script
    
    Returns:
        StdioServerParameters: Configured server parameters
    """
    # Pass environment variables to the MCP server subprocess
    # This ensures credentials are available to the server
    env = os.environ.copy()
    
    return StdioServerParameters(
        command="python",
        args=[server_path],
        env=env
    )

