#!/usr/bin/env bash
# Start the SSE MCP server (ACI + Intersight tools) on port 8003 after reboot or when Docker was stopped.
# Usage: from repo root: ./scripts/start_mcp_aci_sse_docker.sh
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
cd "${REPO_ROOT}"

echo "Starting mcp-aci-server (SSE on :8003)..."
docker compose up -d mcp-aci-server
docker compose ps mcp-aci-server
echo ""
echo "Endpoint for Claude MCP config: http://localhost:8003/sse"
echo "Tip: wait until the container is healthy, then reload MCP in Claude Code."
