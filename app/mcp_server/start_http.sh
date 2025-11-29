#!/bin/bash
# Start MCP Server in HTTP mode
# This script starts the custom MCP server with HTTP transport (SSE)

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}🚀 Custom Agent MCP Server Startup${NC}"
echo -e "${BLUE}========================================${NC}"
echo ""

# Check if .env file exists
if [ ! -f "../../.env" ]; then
    echo -e "${YELLOW}⚠️  Warning: .env file not found in project root${NC}"
    echo -e "${YELLOW}   The server will use default environment variables${NC}"
    echo ""
fi

# Load environment variables if .env exists
if [ -f "../../.env" ]; then
    echo -e "${GREEN}✅ Loading environment variables from .env${NC}"
    export $(cat ../../.env | grep -v '^#' | xargs)
fi

# Set transport to HTTP
export MCP_TRANSPORT=http
export MCP_HTTP_PORT=${MCP_HTTP_PORT:-8003}
export MCP_HTTP_HOST=${MCP_HTTP_HOST:-0.0.0.0}

echo -e "${GREEN}✅ Configuration:${NC}"
echo -e "   • Transport: HTTP (SSE)"
echo -e "   • Host: ${MCP_HTTP_HOST}"
echo -e "   • Port: ${MCP_HTTP_PORT}"
echo -e "   • ACI URL: ${APIC_BASE_URL}"
echo -e "   • Intersight URL: ${INTERSIGHT_BASE_URL}"
echo -e "   • RAG Server: ${RAG_SERVER_URL}"
echo ""

echo -e "${BLUE}📡 Server will be available at:${NC}"
echo -e "   http://localhost:${MCP_HTTP_PORT}/sse"
echo ""

echo -e "${GREEN}🟢 Starting server...${NC}"
echo ""

# Start the server
python3 custom_server.py --http





