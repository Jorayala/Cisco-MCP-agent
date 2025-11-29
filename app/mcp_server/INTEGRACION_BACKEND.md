# 🔄 INTEGRACIÓN BACKEND ↔ MCP SERVER

## 📊 SITUACIÓN ACTUAL

### ❌ Problema Identificado:

**El backend NO estaba apuntando a `custom_server.py`**

1. **Backend usa STDIO** (no HTTP) para comunicarse con el MCP server
2. **Backend apuntaba a**: `/app/mcp_server_external/main.py`
3. **Necesitamos que apunte a**: `custom_server.py`

---

## ✅ SOLUCIÓN IMPLEMENTADA

### Configuración Actualizada en `.env`:

```bash
# ========================================
# MCP SERVER PATH CONFIGURATION
# ========================================
MCP_SERVER_PATH=/Users/jorgealonsoayala/Library/CloudStorage/OneDrive-Cisco/2025/Master AI/Last_Cicle/ConstruccionAppsBasadasLLM/Lab_LangGraph/Custom-Agent-Grupo40/app/mcp_server/custom_server.py
```

---

## 🔧 CÓMO FUNCIONA LA INTEGRACIÓN

### Arquitectura:

```
┌─────────────┐
│  Frontend   │
│ (React/Vue) │
└──────┬──────┘
       │ HTTP
       ↓
┌─────────────────────┐
│   Backend (8002)    │
│   FastAPI Server    │
└──────┬──────────────┘
       │ STDIO (subproceso)
       ↓
┌─────────────────────────────┐
│   custom_server.py (STDIO)  │
│   • get_aci_tenants()       │
│   • get_intersight_servers()│
│   • ask_rag()               │
│   • 9 herramientas total    │
└─────────────────────────────┘
```

### Flujo de Ejecución:

1. **Usuario** envía pregunta desde el frontend → Backend (puerto 8002)
2. **Backend** inicializa el agente y necesita conectarse al MCP server
3. **Backend** lee `MCP_SERVER_PATH` del `.env`
4. **Backend** lanza `custom_server.py` como **subproceso STDIO**
5. **Backend** carga las herramientas disponibles
6. **LLM** decide qué herramienta usar (ej: `get_aci_tenants()`)
7. **Backend** ejecuta la herramienta via MCP
8. **MCP Server** autentica con ACI/Intersight y obtiene datos
9. **Backend** recibe respuesta y la envía al frontend

---

## 🔀 DOS MODOS DE OPERACIÓN

### MODO 1: STDIO (Usado por el Backend) ✅

**Configuración actual del backend:**

```python
# En main.py
mcp_server_path = os.getenv("MCP_SERVER_PATH", "...")
custom_agent_parameters = get_server_parameters(mcp_server_path)

# El backend lanza custom_server.py como subproceso
# Se comunica via stdin/stdout (pipes)
async with stdio_client(server_params) as (read, write):
    async with ClientSession(read, write) as session:
        # Carga herramientas y ejecuta
```

**Ventajas:**
- ✅ Comunicación directa (sin red)
- ✅ Más rápido (sin overhead HTTP)
- ✅ Ideal para arquitectura integrada
- ✅ El backend controla el ciclo de vida del servidor

**Cuándo se usa:**
- Backend → MCP Server (integración interna)

---

### MODO 2: HTTP/SSE (Para Uso Externo) 🌐

**Configuración HTTP que implementamos:**

```bash
# Iniciar manualmente:
python3 custom_server.py --http

# Se expone en:
http://localhost:8003/sse
```

**Ventajas:**
- ✅ Accesible desde cualquier cliente HTTP
- ✅ Ideal para pruebas independientes
- ✅ Permite múltiples clientes
- ✅ Útil para debugging

**Cuándo se usa:**
- Pruebas independientes del MCP server
- Desarrollo y debugging
- Integración con otros clientes (no LangChain)
- Claude Desktop u otros clientes MCP externos

---

## 📝 CONFIGURACIÓN ACTUAL (Después de cambios)

### Variables en `.env`:

```bash
# Backend usa esto para encontrar el MCP server
MCP_SERVER_PATH=/path/to/custom_server.py

# Solo para modo HTTP independiente (no usado por backend)
MCP_TRANSPORT=stdio  # Cambiar a 'http' solo para uso standalone
MCP_HTTP_PORT=8003

# Credenciales (usadas por ambos modos)
APIC_BASE_URL=https://10.96.253.245
APIC_USERNAME=admin
APIC_PASSWORD=Cisco123
INTERSIGHT_API_KEY=...
INTERSIGHT_SECRET_KEY=...
```

---

## 🚀 CÓMO USAR DESDE EL FRONTEND

### 1. Asegurar que el Backend esté corriendo:

```bash
docker ps
# Debe mostrar:
# custom-agent-backend en puerto 8002
```

### 2. Verificar la configuración:

```bash
# Ver que MCP_SERVER_PATH esté configurado
grep MCP_SERVER_PATH /path/to/.env
```

### 3. Hacer una pregunta desde el frontend:

```javascript
// Frontend hace petición al backend
POST http://localhost:8002/custom/ask
{
  "question": "¿Cuántos tenants hay en mi ACI?"
}

// Backend:
// 1. Lanza custom_server.py en modo STDIO
// 2. Carga herramienta get_aci_tenants()
// 3. El LLM decide usarla
// 4. Ejecuta y obtiene respuesta
// 5. Retorna al frontend

// Respuesta:
{
  "answer": "Hay 5 tenants en ACI: common, infra, Production, ...",
  "tools_used": ["get_aci_tenants"],
  "execution_steps": [...]
}
```

---

## 🧪 PRUEBAS

### Prueba 1: Verificar MCP Server Standalone (STDIO)

```bash
cd Custom-Agent-Grupo40/app/mcp_server
python3 test_tools.py
```

Esto prueba las herramientas directamente sin HTTP.

### Prueba 2: Verificar MCP Server HTTP (Opcional)

```bash
cd Custom-Agent-Grupo40/app/mcp_server
python3 custom_server.py --http
# En otra terminal:
curl http://localhost:8003/health
```

### Prueba 3: Verificar Backend con Frontend

1. Asegurar que el backend esté corriendo (puerto 8002)
2. Desde el frontend, hacer una pregunta
3. Verificar logs del backend para ver:
   - MCP server path usado
   - Herramientas cargadas
   - Ejecución del agente

---

## 🔍 TROUBLESHOOTING

### Error: "No module named 'mcp'"

**Causa**: Dependencias no instaladas

**Solución**:
```bash
cd Custom-Agent-Grupo40/app
pip install -r requirements.txt
# O si hay un venv:
source venv/bin/activate  # o venv\Scripts\activate en Windows
pip install -r requirements.txt
```

### Error: "ModuleNotFoundError" en custom_server.py

**Causa**: El backend lanza custom_server.py pero las dependencias no están instaladas

**Solución**:
```bash
# Instalar dependencias en el ambiente donde corre el backend
cd Custom-Agent-Grupo40/app
pip install -r requirements.txt
```

### Backend no encuentra custom_server.py

**Causa**: MCP_SERVER_PATH no está configurado o es incorrecto

**Solución**:
```bash
# Verificar que exista en .env:
grep MCP_SERVER_PATH .env

# Debe apuntar a la ruta completa de custom_server.py
```

### Backend usa el servidor externo

**Causa**: Variable MCP_SERVER_PATH no está en el .env o el Docker no la ve

**Solución Docker**:
```yaml
# En docker-compose.yml asegurar que .env se monte:
environment:
  - MCP_SERVER_PATH=/app/mcp_server/custom_server.py
# O
env_file:
  - .env
```

---

## 📊 RESUMEN

| Aspecto | STDIO (Backend) | HTTP (Standalone) |
|---------|----------------|-------------------|
| **Uso** | Backend → MCP | Pruebas, Debugging |
| **Puerto** | No requiere | 8003 |
| **Configuración** | `MCP_SERVER_PATH` | `MCP_TRANSPORT=http` |
| **Inicio** | Automático (backend) | Manual (`--http`) |
| **Acceso** | Solo backend | Cualquier cliente |

---

## ✅ CHECKLIST DE VERIFICACIÓN

- [x] `MCP_SERVER_PATH` agregado al `.env`
- [x] Apunta a `custom_server.py` (no al servidor externo)
- [ ] Dependencias instaladas (`pip install -r requirements.txt`)
- [ ] Backend reiniciado para leer nueva configuración
- [ ] Prueba desde frontend funciona

---

## 🎯 PRÓXIMOS PASOS

1. **Instalar dependencias**:
   ```bash
   cd Custom-Agent-Grupo40/app
   pip install -r requirements.txt
   ```

2. **Reiniciar el backend** (si está en Docker):
   ```bash
   docker-compose restart custom-agent-backend
   ```

3. **Probar desde el frontend**:
   - Hacer pregunta: "¿Cuántos tenants hay en mi ACI?"
   - Verificar respuesta

4. **Revisar logs** para confirmar que usa custom_server.py:
   ```bash
   docker logs custom-agent-backend
   # Buscar: "Using MCP server: .../custom_server.py"
   ```

---

**Fecha**: 14 de Noviembre 2025  
**Autor**: Configuración automática





