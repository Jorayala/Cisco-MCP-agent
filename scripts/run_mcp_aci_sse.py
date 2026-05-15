#!/usr/bin/env python3
"""
SSE entrypoint for the mcp-aci-server Docker image.

The image's main.py uses MCP stdio by default; in detached Docker containers stdin
is closed, so the process exits immediately. This module loads the same tools and
runs FastMCP with SSE on 0.0.0.0 so the service stays up and clients can connect.

Environment:
  MCP_ACI_HOST — bind address (default: 0.0.0.0)
  MCP_ACI_PORT — listen port (default: 8003)
"""
from __future__ import annotations

import importlib.util
import os
import sys


def main() -> None:
    host = os.getenv("MCP_ACI_HOST", "0.0.0.0")
    port = int(os.getenv("MCP_ACI_PORT", "8003"))
    main_py = "/app/main.py"
    spec = importlib.util.spec_from_file_location("apic_mcp", main_py)
    if spec is None or spec.loader is None:
        print(f"Cannot load {main_py}", file=sys.stderr)
        sys.exit(1)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.mcp.settings.host = host
    mod.mcp.settings.port = port
    mod.mcp.run(transport="sse")


if __name__ == "__main__":
    main()
