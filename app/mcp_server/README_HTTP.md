# Custom Agent MCP Server - HTTP Mode

## 📋 Resumen

Este servidor MCP expone herramientas para:
- **Cisco Intersight**: servidores, políticas, alarmas
- **Cisco ACI**: tenants, contratos, EPGs, health
- **RAG**: consultas al sistema RAG en puerto 8001

## 🚀 Inicio Rápido

### Opción 1: Usar Script de Inicio (Recomendado)

```bash
cd Custom-Agent-Grupo40/app/mcp_server
chmod +x start_http.sh
./start_http.sh
```

### Opción 2: Iniciar Manualmente con Python

```bash
cd Custom-Agent-Grupo40/app/mcp_server

# Con HTTP (SSE)
python3 custom_server.py --http

# Con STDIO (por defecto)
python3 custom_server.py
```

### Opción 3: Usar Variables de Entorno

```bash
# Configurar en .env
MCP_TRANSPORT=http
MCP_HTTP_PORT=8003
MCP_HTTP_HOST=0.0.0.0

# Iniciar
python3 custom_server.py
```

## 🔌 Endpoints Disponibles

Una vez iniciado en modo HTTP, el servidor estará disponible en:

- **Endpoint Principal**: `http://localhost:8003/sse`
- **Health Check**: `http://localhost:8003/health`

## 🛠️ Herramientas Disponibles

### Cisco Intersight

1. **get_intersight_servers** - Obtener lista de servidores
   ```
   "¿Cuántos servidores tenemos?"
   "Muéstrame los servidores C220"
   ```

2. **get_intersight_policies** - Obtener políticas
   ```
   "¿Qué políticas de boot existen?"
   "Lista todas las políticas"
   ```

3. **get_intersight_alarms** - Obtener alarmas activas
   ```
   "¿Hay alarmas críticas?"
   "Muestra todas las alarmas"
   ```

### Cisco ACI

4. **get_aci_tenants** - Obtener lista de tenants
   ```
   "¿Cuántos tenants hay en ACI?"
   "Lista todos los tenants"
   ```

5. **get_aci_contracts** - Obtener contratos
   ```
   "¿Qué contratos existen en el tenant Production?"
   "Lista todos los contratos"
   ```

6. **get_aci_epgs** - Obtener EPGs
   ```
   "Muestra los EPGs en Production"
   "Lista todos los EPGs"
   ```

7. **get_aci_health_score** - Obtener estado de salud del fabric
   ```
   "¿Cuál es el estado de salud de ACI?"
   "¿Está saludable la red?"
   ```

### RAG System

8. **ask_rag** - Consultar documentación técnica
   ```
   "¿Cómo configuro políticas de boot en Intersight?"
   "¿Qué es la autenticación de Intersight?"
   ```

### Utilidades

9. **get_system_summary** - Resumen completo de todos los sistemas
   ```
   "Dame un resumen del sistema"
   "¿Cuál es el estado general?"
   ```

## 📝 Configuración

### Variables de Entorno (en `.env`)

```bash
# ========================================
# MCP SERVER CONFIGURATION
# ========================================
MCP_TRANSPORT=http          # "stdio" o "http"
MCP_HTTP_HOST=0.0.0.0      # Host para HTTP
MCP_HTTP_PORT=8003          # Puerto (evita conflicto con 8000, 8002)

# ========================================
# CISCO ACI/APIC
# ========================================
APIC_BASE_URL=https://10.96.253.245
APIC_USERNAME=admin
APIC_PASSWORD=Cisco123

# ========================================
# CISCO INTERSIGHT
# ========================================
INTERSIGHT_BASE_URL=https://intersight.com
INTERSIGHT_API_KEY=tu_api_key
INTERSIGHT_SECRET_KEY="-----BEGIN RSA PRIVATE KEY-----
...
-----END RSA PRIVATE KEY-----"

# ========================================
# RAG SERVER
# ========================================
RAG_SERVER_URL=http://localhost:8001
```

## 🔍 Verificar Estado

### Ver Puertos Ocupados

```bash
docker ps
# Debería mostrar:
# - Puerto 8000: Backend principal
# - Puerto 8002: Custom agent backend
# - Puerto 8003: MCP Server (este servidor)
```

### Probar Conexión

```bash
# Health check
curl http://localhost:8003/health

# Listar herramientas disponibles (depende del cliente MCP)
# El endpoint SSE requiere un cliente MCP compatible
```

## 🐛 Solución de Problemas

### Error: Puerto en Uso

Si ves `Address already in use`:

```bash
# Ver qué está usando el puerto
lsof -i :8003

# Cambiar el puerto en .env
MCP_HTTP_PORT=8004
```

### Error: No se puede conectar a ACI

Verifica credenciales en `.env`:
```bash
echo $APIC_BASE_URL
echo $APIC_USERNAME
# No mostrar password por seguridad
```

### Error: Intersight Authentication Failed

Verifica que:
1. `INTERSIGHT_API_KEY` esté configurado
2. `INTERSIGHT_SECRET_KEY` incluya el formato completo (BEGIN/END)
3. La clave no tenga espacios extras

## 📊 Diferencia entre STDIO y HTTP

| Aspecto | STDIO | HTTP (SSE) |
|---------|-------|------------|
| **Uso** | Claude Desktop, integración directa | REST API, web clients |
| **Conexión** | Estándar I/O (pipes) | HTTP Server |
| **Puerto** | No requiere | 8003 (configurable) |
| **Acceso** | Local únicamente | Red (localhost o remoto) |
| **Ideal para** | Desarrollo local, Claude | Producción, API REST |

## 🚦 Estado de Servicios

### Verificar que todo esté corriendo:

```bash
# 1. Backend principal (puerto 8000)
curl http://localhost:8000/health

# 2. Custom agent backend (puerto 8002)
curl http://localhost:8002/health

# 3. MCP Server (puerto 8003)
curl http://localhost:8003/health

# 4. RAG Server (puerto 8001)
curl http://localhost:8001/health
```

## 📚 Ejemplos de Uso

### Consulta Simple

Una vez que el servidor esté corriendo y conectado a un cliente MCP:

```
Usuario: "¿Cuántos tenants hay en mi ACI?"

Servidor MCP: 
1. Llama a la herramienta get_aci_tenants()
2. Autentica con APIC
3. Obtiene lista de tenants
4. Retorna JSON con count y detalles
```

### Respuesta Esperada

```json
{
  "count": 5,
  "tenants": [
    {"name": "common", "description": "Common tenant", "dn": "uni/tn-common"},
    {"name": "infra", "description": "Infrastructure", "dn": "uni/tn-infra"},
    {"name": "Production", "description": "Prod environment", "dn": "uni/tn-Production"},
    ...
  ]
}
```

## 🔐 Seguridad

- El servidor usa **HTTP sin cifrado** por defecto
- Para producción, considera usar un proxy reverso con HTTPS
- Las credenciales se cargan desde `.env` (no commitear)
- ACI usa autenticación por cookie
- Intersight usa firma RSA SHA-256

## 📞 Soporte

Para problemas o preguntas, revisa los logs del servidor que muestran:
- Modo de transporte activo
- URLs configuradas
- Errores de autenticación
- Estado de llamadas a las APIs





