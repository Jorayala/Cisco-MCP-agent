# ⚠️ SOLUCIÓN: Error "No module named 'mcp'"

## 🔍 PROBLEMA IDENTIFICADO

```bash
ModuleNotFoundError: No module named 'mcp'
```

### Causa Raíz:
**Python 3.9 NO es compatible con MCP (requiere Python 3.10+)**

Error específico:
```
ERROR: Could not find a version that satisfies the requirement mcp>=1.9.1
Requires-Python >=3.10
```

---

## ✅ SOLUCIÓN

### Tu Sistema:
- ❌ Python 3.9.6 (por defecto, `python3`)
- ✅ Python 3.12.12 (disponible, `python3.12`)

### Pasos para Solucionar:

#### OPCIÓN 1: Usar Python 3.12 directamente (Sin venv)

```bash
cd Custom-Agent-Grupo40/app
python3.12 -m pip install -r requirements.txt
```

#### OPCIÓN 2: Crear un Virtual Environment con Python 3.12 (Recomendado)

```bash
cd Custom-Agent-Grupo40/app

# Crear venv con Python 3.12
python3.12 -m venv venv

# Activar venv
source venv/bin/activate

# Instalar dependencias
pip install -r requirements.txt

# Verificar
python --version  # Debe mostrar Python 3.12
```

---

## 🐳 IMPORTANTE: Backend en Docker

El backend está corriendo en Docker y **ya tiene las dependencias instaladas**.

### Configuración Docker:

```yaml
# docker-compose.yml o Dockerfile ya tiene:
FROM python:3.11-slim  # o similar (Python 3.10+)
RUN pip install -r requirements.txt
```

**El backend en Docker NO necesita instalar nada** - ya funciona.

### ¿Por qué el error en tu terminal?

Estás intentando ejecutar `custom_server.py` **fuera del Docker**, directamente en macOS con Python 3.9.

---

## 🎯 DOS ESCENARIOS DE USO

### ESCENARIO 1: Backend usa custom_server.py (vía Docker) ✅

**Estado actual**: El backend en Docker puede ejecutar custom_server.py

**Flujo**:
```
Frontend → Backend (Docker Puerto 8002) 
          ↓ STDIO
          custom_server.py (dentro de Docker)
          ↓
          ACI/Intersight/RAG
```

**Acción requerida**: 
```bash
# Solo reiniciar el backend para que use custom_server.py
docker-compose restart custom-agent-backend

# O si no está en compose:
docker restart custom-agent-backend
```

---

### ESCENARIO 2: Ejecutar custom_server.py localmente (pruebas) 🧪

**Para pruebas locales** necesitas Python 3.12:

#### Paso 1: Crear venv con Python 3.12

```bash
cd Custom-Agent-Grupo40/app
python3.12 -m venv venv_mcp
source venv_mcp/bin/activate
```

#### Paso 2: Instalar dependencias

```bash
pip install -r requirements.txt
```

#### Paso 3: Ejecutar el servidor

```bash
cd mcp_server

# Modo STDIO (pruebas directas)
python test_tools.py

# Modo HTTP (servidor independiente)
python custom_server.py --http
```

---

## 📋 CONFIGURACIÓN BACKEND (Ya está lista)

### Variables en `.env`:

```bash
# ✅ Ya agregado
MCP_SERVER_PATH=/Users/jorgealonsoayala/Library/CloudStorage/OneDrive-Cisco/2025/Master AI/Last_Cicle/ConstruccionAppsBasadasLLM/Lab_LangGraph/Custom-Agent-Grupo40/app/mcp_server/custom_server.py

# Credenciales (ya configuradas)
APIC_BASE_URL=https://10.96.253.245
APIC_USERNAME=admin
APIC_PASSWORD=Cisco123
INTERSIGHT_API_KEY=...
INTERSIGHT_SECRET_KEY=...
```

### Reiniciar Backend:

```bash
# Si está en Docker Compose
docker-compose restart custom-agent-backend

# Si es contenedor standalone
docker restart custom-agent-backend

# Verificar logs
docker logs -f custom-agent-backend
```

**Busca en los logs**:
```
Using MCP server: .../custom_server.py
MCP session initialized
Found 9 tools from MCP server
  - get_aci_tenants: ...
  - get_intersight_servers: ...
  ...
```

---

## 🚀 INICIO RÁPIDO

### Para usar desde el Frontend (Producción):

```bash
# 1. Asegurar que el backend esté corriendo
docker ps | grep custom-agent-backend

# 2. Si no está corriendo, iniciarlo
docker-compose up -d custom-agent-backend

# 3. Verificar logs
docker logs -f custom-agent-backend

# 4. Desde el frontend, hacer preguntas
# El backend usará custom_server.py automáticamente
```

### Para pruebas locales (Desarrollo):

```bash
# 1. Crear venv con Python 3.12
cd Custom-Agent-Grupo40/app
python3.12 -m venv venv_mcp
source venv_mcp/bin/activate

# 2. Instalar dependencias
pip install -r requirements.txt

# 3. Probar herramientas
cd mcp_server
python test_tools.py

# 4. O iniciar servidor HTTP
python custom_server.py --http
```

---

## 🔧 COMANDOS COMPLETOS

### Instalación Local (una vez):

```bash
#!/bin/bash
# Script de instalación local

cd "/Users/jorgealonsoayala/Library/CloudStorage/OneDrive-Cisco/2025/Master AI/Last_Cicle/ConstruccionAppsBasadasLLM/Lab_LangGraph/Custom-Agent-Grupo40/app"

echo "🔍 Verificando Python 3.12..."
python3.12 --version || { echo "❌ Python 3.12 no encontrado"; exit 1; }

echo "📦 Creando virtual environment..."
python3.12 -m venv venv_mcp

echo "✅ Activando venv..."
source venv_mcp/bin/activate

echo "📥 Instalando dependencias..."
pip install --upgrade pip
pip install -r requirements.txt

echo "✅ Instalación completa!"
echo ""
echo "Para activar el venv en el futuro:"
echo "  source venv_mcp/bin/activate"
echo ""
echo "Para probar el MCP server:"
echo "  cd mcp_server"
echo "  python test_tools.py"
```

### Uso Diario:

```bash
# Activar venv
cd Custom-Agent-Grupo40/app
source venv_mcp/bin/activate

# Probar
cd mcp_server
python test_tools.py

# Desactivar venv cuando termines
deactivate
```

---

## 📊 RESUMEN

| Componente | Python Requerido | Estado | Acción |
|------------|------------------|--------|---------|
| **Backend (Docker)** | Python 3.10+ | ✅ OK | Reiniciar container |
| **custom_server.py (local)** | Python 3.12 | ⚠️ Requiere venv | Crear venv |
| **test_tools.py (local)** | Python 3.12 | ⚠️ Requiere venv | Crear venv |

---

## ✅ CHECKLIST

### Para usar desde el Frontend:
- [x] `MCP_SERVER_PATH` configurado en `.env`
- [x] Credenciales ACI/Intersight en `.env`
- [ ] Backend reiniciado (`docker restart custom-agent-backend`)
- [ ] Logs verificados (debe cargar custom_server.py)
- [ ] Prueba desde frontend ("¿Cuántos tenants hay en mi ACI?")

### Para pruebas locales:
- [ ] Venv creado con Python 3.12
- [ ] Dependencias instaladas en venv
- [ ] `test_tools.py` ejecutado con éxito
- [ ] custom_server.py inicia sin errores

---

## 🎯 PRÓXIMO PASO INMEDIATO

**Para usar desde el frontend (lo más importante)**:

```bash
# 1. Reiniciar el backend
docker restart custom-agent-backend

# 2. Ver logs
docker logs -f custom-agent-backend

# 3. Cuando veas "Custom Agent initialized successfully", probar desde frontend
```

**Para pruebas locales (opcional)**:

```bash
# 1. Crear venv
cd Custom-Agent-Grupo40/app
python3.12 -m venv venv_mcp
source venv_mcp/bin/activate

# 2. Instalar
pip install -r requirements.txt

# 3. Probar
cd mcp_server
python test_tools.py
```

---

**¿Necesitas más ayuda?** Consulta `INTEGRACION_BACKEND.md` para detalles completos.

**Fecha**: 14 de Noviembre 2025





