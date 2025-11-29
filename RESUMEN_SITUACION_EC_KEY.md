# 🔑 Resumen: Problema de Autenticación Intersight con EC Keys

**Fecha**: 29 de noviembre de 2025  
**Estado**: Código actualizado para soportar EC, pero 401 Unauthorized persiste

---

## ✅ Lo que Ya Funciona

1. ✅ **Código actualizado** para soportar RSA y EC keys
2. ✅ **Detección automática** del tipo de clave (RSA vs EC)
3. ✅ **Firma ECDSA-SHA256** implementada correctamente
4. ✅ **Clave EC cargada** correctamente en Docker
5. ✅ **API Key actualizado** en `.env`

### Evidencia en Logs:

```
2025-11-29 16:18:45,221 - INFO - [AUTH] Using ECDSA-SHA256 signature
```

---

## ❌ Problema Actual

**Error**: `401 Unauthorized` al llamar a Intersight API

```
HTTP Request: GET https://intersight.com/api/v1/compute/PhysicalSummaries 
"HTTP/1.1 401 Unauthorized"
```

---

## 🔍 Posibles Causas del 401

### 1. **Permisos del API Key**

El API Key podría no tener los permisos necesarios.

**Verificar en Intersight:**
1. Login a https://intersight.com
2. Settings → API → API Keys
3. Buscar el API Key: `60264b767564612d330b3898/...`
4. Verificar:
   - ✅ Estado: **Active** (no Inactive)
   - ✅ Permisos: **Read-Only** mínimo (o Administrator)
   - ✅ No expirado

### 2. **API Key No Corresponde a la Clave Privada**

Cada vez que generas un API Key, Intersight genera un **par de claves**:
- **Clave Pública**: Queda en Intersight
- **Clave Privada**: Descargas el `.pem`

Si regeneraste el API Key pero no descargaste la nueva clave privada, habrá mismatch.

**Solución:**
1. Eliminar el API Key actual en Intersight
2. Generar uno nuevo
3. Descargar el `.pem` que Intersight proporciona
4. Copiar **exactamente** el contenido del `.pem` al `.env`

### 3. **Perfil Incorrecto**

El API Key puede estar asociado a un perfil/organización diferente.

**Verificar:**
- El API Key debe estar en el mismo perfil/organización donde están los 29 servidores

---

## 🚀 Opciones de Solución

### OPCIÓN A: Usar Credenciales RSA Antiguas (RÁPIDO)

**Para tu presentación**, usa las credenciales que ya funcionaban:

```bash
# Restaurar credenciales RSA antiguas
cd Cisco_MCP_Agent_APP

# Editar .env y poner:
INTERSIGHT_API_KEY=5983e7b43e95200001be21cf/62684bec7564612d3052750c/659ea80e7564613001ae86e7
INTERSIGHT_SECRET_KEY="-----BEGIN RSA PRIVATE KEY-----
MIIEogIBAAKCAQEAwtAtoU4i0OJ...
(clave RSA completa)
-----END RSA PRIVATE KEY-----"

# Reiniciar
docker-compose down && docker-compose up -d
```

**Ventaja**: Funciona inmediatamente (18 servidores)  
**Desventaja**: No son los 29 servidores del nuevo perfil

---

### OPCIÓN B: Regenerar API Key EC en Intersight (RECOMENDADO)

1. **Eliminar API Key actual** (si existe) en Intersight
2. **Generar nuevo API Key**:
   - Settings → API → API Keys → Generate API Key
   - Descripción: "Demo para proyecto final"
   - **IMPORTANTE**: Descargar el `.pem` cuando lo genere
3. **Copiar exactamente** el contenido del `.pem` a `.env`:

```bash
# Copiar API Key ID (3 partes separadas por /)
INTERSIGHT_API_KEY=<KeyId>/<ApiKeyId>/<ApiKeySecret>

# Copiar EXACTAMENTE el contenido del .pem (EC PRIVATE KEY)
INTERSIGHT_SECRET_KEY="-----BEGIN EC PRIVATE KEY-----
MIGHAgEAMBMGByqGSM49AgEGCCqGSM49AwEHBG0wawIBAQQg1+5j8Xy676IKSO6e
sxmVrt2BpvD8b4uAlwTi2n4papuhRANCAATNWRwlHo9UQsXxfxs340eTbgIOHFek
jzl24NglQn8kNSiYctuP8PZMRmhQICzTxe9Fm9tWXRKZQeOiTVaLFe5R
-----END EC PRIVATE KEY-----"
```

4. **Reiniciar Docker**:
```bash
cd Cisco_MCP_Agent_APP
docker-compose down
docker-compose up -d

# Esperar 15 segundos
sleep 15

# Probar
curl -X POST http://localhost:8002/custom/ask \
  -H "Content-Type: application/json" \
  -d '{"question":"¿Cuántos servidores hay?","thread_id":"test"}'
```

---

### OPCIÓN C: Contactar Soporte de Intersight

Si regenerar el API Key no funciona, puede haber un problema de permisos en el perfil.

---

## 📊 Verificación del API Key en Intersight

### Pasos para verificar:

1. Login a https://intersight.com
2. Settings (⚙️) → API
3. API Keys tab
4. Buscar el Key ID que comienza con: `60264b76...`

### Información a verificar:

| Campo | Valor Esperado |
|-------|----------------|
| **Status** | 🟢 Active |
| **Expiration** | No expirado |
| **Permissions** | Read-Only (mínimo) |
| **Organization** | El que tiene los 29 servidores |
| **Last Used** | Debería actualizarse al hacer requests |

---

## 🎯 Recomendación para Tu Presentación

**Para asegurar que funcione:**

1. **Opción más segura**: Usar Opción A (credenciales RSA antiguas que funcionan)
2. **Si quieres 29 servidores**: Intentar Opción B (regenerar API Key)
3. **Si falla Opción B**: Volver a Opción A para la demo

---

## 📝 Código Ya Actualizado

El código **YA soporta EC keys** correctamente:

```python
# app/mcp_server/custom_server.py (líneas 117-124)

elif isinstance(private_key, ec.EllipticCurvePrivateKey):
    # EC key - use ECDSA
    logger.info("[AUTH] Using ECDSA-SHA256 signature")
    signature = private_key.sign(
        signing_string.encode(),
        ec.ECDSA(hashes.SHA256())
    )
    algorithm = "ecdsa-sha256"
```

Solo falta que el API Key en Intersight esté correctamente configurado.

---

## ✅ Próximos Pasos

1. Decide qué opción usar (A o B)
2. Si eliges B, regenera el API Key en Intersight
3. Copia las credenciales exactas al `.env`
4. Reinicia Docker
5. Prueba con una consulta simple

---

**¿Qué opción prefieres?**
- A) Restaurar RSA antiguas (funciona ya, 18 servidores)
- B) Regenerar API Key EC (para tener 29 servidores)

