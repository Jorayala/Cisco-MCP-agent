# 🔑 SOLUCIÓN: Problema de Autenticación Intersight (401 Unauthorized)

**Fecha**: 29 de noviembre de 2025  
**Problema**: 401 Unauthorized al consultar Intersight con nuevas credenciales

---

## 🔍 Diagnóstico

### Credenciales Antiguas vs Nuevas

| Aspecto | Antiguas | Nuevas |
|---------|----------|--------|
| **API Key** | `5983e7b43e95200001be21cf/...` | `60264b767564612d330b3898/...` |
| **Private Key Type** | **RSA** (`-----BEGIN RSA PRIVATE KEY-----`) | **EC** (`-----BEGIN EC PRIVATE KEY-----`) |
| **Estado** | ✅ Funcionaba (18 servidores) | ❌ 401 Unauthorized (29 servidores) |

### Error Encontrado

```
2025-11-29 15:26:10,525 - INFO - HTTP Request: GET https://intersight.com/api/v1/compute/PhysicalSummaries "HTTP/1.1 401 Unauthorized"
2025-11-29 15:26:10,527 - ERROR - Error fetching Intersight servers: Client error '401 Unauthorized'
```

---

## ❓ ¿Por qué Falla?

El código actual en `app/mcp_server/custom_server.py` está configurado para **firmar con RSA-SHA256**, pero tu nuevo API key usa **EC (Elliptic Curve)**.

### Código Actual (Solo RSA):

```python
# app/mcp_server/custom_server.py (línea ~50)

from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives import hashes

# Load private key
private_key = serialization.load_pem_private_key(
    INTERSIGHT_SECRET_KEY.encode('utf-8'),
    password=None,
    backend=default_backend()
)

# Sign with RSA-SHA256
signature = private_key.sign(
    signing_string.encode('utf-8'),
    padding.PKCS1v15(),      # ← RSA padding (NO funciona con EC)
    hashes.SHA256()
)
```

**El problema**: 
- `padding.PKCS1v15()` es **específico de RSA**
- Las llaves EC (Elliptic Curve) usan **ECDSA** para firmar
- Intersight acepta ambos, pero el código debe detectar qué tipo usar

---

## ✅ SOLUCIÓN 1: Usar Llaves RSA (Más Fácil)

### Opción A: Generar Nuevo API Key con RSA

1. Ve a Intersight → Settings → API Keys
2. Genera un nuevo API key
3. **En el tipo de llave, selecciona RSA (2048 bits)**
4. Descarga el `.pem` file
5. Copia el contenido a `INTERSIGHT_SECRET_KEY` en `.env`

**Ventaja**: No requiere cambios en el código  
**Desventaja**: Necesitas crear un nuevo API key

---

## ✅ SOLUCIÓN 2: Modificar Código para Soportar EC

### Paso 1: Actualizar `app/mcp_server/custom_server.py`

```python
# app/mcp_server/custom_server.py

from cryptography.hazmat.primitives.asymmetric import rsa, ec, padding
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.backends import default_backend

def generate_intersight_auth_signature(signing_string: str, private_key_pem: str) -> str:
    """
    Generate authentication signature for Intersight API.
    Supports both RSA and EC (Elliptic Curve) keys.
    """
    
    # Load private key
    private_key = serialization.load_pem_private_key(
        private_key_pem.encode('utf-8'),
        password=None,
        backend=default_backend()
    )
    
    # Detect key type and sign accordingly
    if isinstance(private_key, rsa.RSAPrivateKey):
        # RSA key - use PKCS1v15 padding
        signature = private_key.sign(
            signing_string.encode('utf-8'),
            padding.PKCS1v15(),
            hashes.SHA256()
        )
        algorithm = "rsa-sha256"
        
    elif isinstance(private_key, ec.EllipticCurvePrivateKey):
        # EC key - use ECDSA
        signature = private_key.sign(
            signing_string.encode('utf-8'),
            ec.ECDSA(hashes.SHA256())
        )
        algorithm = "ecdsa-sha256"
        
    else:
        raise ValueError(f"Unsupported key type: {type(private_key)}")
    
    # Encode signature in base64
    signature_b64 = base64.b64encode(signature).decode('utf-8')
    
    return signature_b64, algorithm


# Luego en la función que genera headers:

def get_intersight_auth_header(method: str, path: str, body: str = ""):
    # ... (preparar signing string) ...
    
    # Generate signature
    signature_b64, algorithm = generate_intersight_auth_signature(
        signing_string, 
        INTERSIGHT_SECRET_KEY
    )
    
    # Build Authorization header
    auth_header = (
        f'Signature keyId="{INTERSIGHT_API_KEY}",'
        f'algorithm="{algorithm}",'  # ← Usar algorithm detectado
        f'headers="(request-target) date digest",'
        f'signature="{signature_b64}"'
    )
    
    return {
        "Date": date,
        "Digest": f"SHA-256={body_digest}",
        "Authorization": auth_header,
        ...
    }
```

**Ventaja**: Soporta ambos tipos de llaves (RSA y EC)  
**Desventaja**: Requiere modificar código

---

## 🚀 RECOMENDACIÓN

### Para Ti (Presentación):

**Usa SOLUCIÓN 1** - Genera un nuevo API key con RSA en Intersight:

```bash
# 1. Ir a Intersight
https://intersight.com → Settings → API Keys → Generate API Key

# 2. Seleccionar:
   - Key Type: RSA 2048
   - Purpose: "Demo API Key para proyecto"

# 3. Descargar el .pem file

# 4. Copiar el contenido completo (incluyendo BEGIN/END) a .env:
INTERSIGHT_SECRET_KEY="-----BEGIN RSA PRIVATE KEY-----
MIIEpAIBAAKCAQEA...
(todo el contenido)
...
-----END RSA PRIVATE KEY-----"

# 5. Reiniciar:
cd Cisco_MCP_Agent_APP
docker-compose down
docker-compose up -d

# 6. Verificar:
curl -X POST http://localhost:8002/custom/ask \
  -H "Content-Type: application/json" \
  -d '{"question":"¿Cuántos servidores hay?","thread_id":"test"}'
```

---

## 📊 Verificación Rápida del Tipo de Llave

```bash
# Ver qué tipo de llave tienes:
grep "BEGIN" .env

# Si ves:
# -----BEGIN RSA PRIVATE KEY-----  → RSA (funcionará)
# -----BEGIN EC PRIVATE KEY-----   → EC (necesita código modificado)
# -----BEGIN PRIVATE KEY-----      → Puede ser RSA o EC (PKCS#8 format)
```

---

## 🎯 Resumen del Problema

1. ✅ **El API key nuevo SÍ está cargado correctamente** en Docker
2. ❌ **La llave privada es EC, pero el código espera RSA**
3. ✅ **Solución fácil**: Generar nuevo API key con RSA en Intersight
4. ✅ **Solución avanzada**: Modificar código para soportar EC

---

## 📝 Para el Futuro

Si necesitas soportar ambos tipos de llaves (útil para producción), implementa la SOLUCIÓN 2 que detecta automáticamente el tipo de llave y firma apropiadamente.

---

**Estado Actual**:
- ✅ Docker configurado correctamente
- ✅ `.env` actualizado con nuevo API key
- ✅ Contenedor reiniciado
- ❌ Autenticación falla (RSA vs EC)

**Próximo Paso**:
- Generar nuevo API key con RSA en Intersight


