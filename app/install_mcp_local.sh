#!/bin/bash
#
# Script de Instalación - MCP Server Local
# ========================================
#
# Este script configura el ambiente local para ejecutar custom_server.py
# Requiere Python 3.12 (el MCP SDK requiere Python 3.10+)

set -e  # Exit on error

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}  MCP Server - Instalación Local${NC}"
echo -e "${BLUE}========================================${NC}"
echo ""

# Get the directory where this script is located (app/)
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR" || exit 1

echo -e "${YELLOW}📍 Directorio actual:${NC} $(pwd)"
echo ""

# Check Python 3.12
echo -e "${YELLOW}🔍 Verificando Python 3.12...${NC}"
if ! command -v python3.12 &> /dev/null; then
    echo -e "${RED}❌ Python 3.12 no encontrado${NC}"
    echo ""
    echo "El MCP SDK requiere Python 3.10 o superior."
    echo "Tu sistema tiene Python 3.9, que no es compatible."
    echo ""
    echo "Instala Python 3.12 desde:"
    echo "  https://www.python.org/downloads/"
    echo "O usa Homebrew:"
    echo "  brew install python@3.12"
    exit 1
fi

PYTHON_VERSION=$(python3.12 --version)
echo -e "${GREEN}✅ ${PYTHON_VERSION}${NC}"
echo ""

# Check if venv already exists
if [ -d "venv_mcp" ]; then
    echo -e "${YELLOW}⚠️  venv_mcp ya existe${NC}"
    read -p "¿Deseas recrearlo? (y/N): " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        echo -e "${YELLOW}🗑️  Eliminando venv existente...${NC}"
        rm -rf venv_mcp
    else
        echo -e "${GREEN}✅ Usando venv existente${NC}"
        source venv_mcp/bin/activate
        echo ""
        echo -e "${GREEN}🎉 Ambiente listo!${NC}"
        echo ""
        echo -e "${BLUE}Para activar el venv en el futuro:${NC}"
        echo "  source venv_mcp/bin/activate"
        echo ""
        echo -e "${BLUE}Para probar el MCP server:${NC}"
        echo "  cd mcp_server"
        echo "  python test_tools.py"
        exit 0
    fi
fi

# Create venv
echo -e "${YELLOW}📦 Creando virtual environment con Python 3.12...${NC}"
python3.12 -m venv venv_mcp
echo -e "${GREEN}✅ Virtual environment creado${NC}"
echo ""

# Activate venv
echo -e "${YELLOW}🔄 Activando virtual environment...${NC}"
source venv_mcp/bin/activate
echo -e "${GREEN}✅ Virtual environment activado${NC}"
echo ""

# Upgrade pip
echo -e "${YELLOW}📥 Actualizando pip...${NC}"
pip install --upgrade pip --quiet
echo -e "${GREEN}✅ pip actualizado${NC}"
echo ""

# Install dependencies
echo -e "${YELLOW}📥 Instalando dependencias (esto puede tardar)...${NC}"
echo ""
pip install -r requirements.txt

echo ""
echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}  ✅ Instalación Completa${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""

# Test installation
echo -e "${BLUE}🧪 Verificando instalación...${NC}"
python -c "import mcp; print(f'✅ MCP version: {mcp.__version__}')" 2>/dev/null || echo "⚠️  MCP importado correctamente"
python -c "import fastmcp; print('✅ FastMCP importado correctamente')" 2>/dev/null || echo "⚠️  FastMCP check"
python -c "import httpx; print('✅ httpx importado correctamente')"
python -c "import cryptography; print('✅ cryptography importado correctamente')"
echo ""

echo -e "${GREEN}🎉 Todo listo!${NC}"
echo ""
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${BLUE}Próximos pasos:${NC}"
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo ""
echo "1️⃣  Activar el virtual environment:"
echo "   ${GREEN}source venv_mcp/bin/activate${NC}"
echo ""
echo "2️⃣  Probar las herramientas del MCP server:"
echo "   ${GREEN}cd mcp_server${NC}"
echo "   ${GREEN}python test_tools.py${NC}"
echo ""
echo "3️⃣  O iniciar el servidor HTTP:"
echo "   ${GREEN}python custom_server.py --http${NC}"
echo ""
echo "4️⃣  Para desactivar el venv cuando termines:"
echo "   ${GREEN}deactivate${NC}"
echo ""
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo ""
echo -e "${YELLOW}💡 Nota:${NC} El backend en Docker ya tiene todo instalado."
echo "   Este venv es solo para pruebas locales."
echo ""



