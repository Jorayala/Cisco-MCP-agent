#!/usr/bin/env python3
"""
Script de diagnóstico para autenticación Intersight con EC keys
"""

import os
import base64
import hashlib
from datetime import datetime
from email.utils import formatdate
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa, ec
from cryptography.hazmat.backends import default_backend

# Load from environment
API_KEY = "60264b767564612d330b3898/685965eb7564613101bfae44/6928d0f575646131015ea88f"

SECRET_KEY = """-----BEGIN EC PRIVATE KEY-----
MIGHAgEAMBMGByqGSM49AgEGCCqGSM49AwEHBG0wawIBAQQg1+5j8Xy676IKSO6e
sxmVrt2BpvD8b4uAlwTi2n4papuhRANCAATNWRwlHo9UQsXxfxs340eTbgIOHFek
jzl24NglQn8kNSiYctuP8PZMRmhQICzTxe9Fm9tWXRKZQeOiTVaLFe5R
-----END EC PRIVATE KEY-----"""

print("="*70)
print("DIAGNÓSTICO DE AUTENTICACIÓN INTERSIGHT CON EC KEY")
print("="*70)

# 1. Verify key type
print("\n1️⃣  VERIFICANDO TIPO DE CLAVE PRIVADA")
print("-" * 70)

try:
    private_key = serialization.load_pem_private_key(
        SECRET_KEY.encode(),
        password=None,
        backend=default_backend()
    )
    
    if isinstance(private_key, rsa.RSAPrivateKey):
        print("❌ Tipo de clave: RSA")
        print("   ⚠️  El API key requiere EC, pero la clave es RSA")
        exit(1)
    elif isinstance(private_key, ec.EllipticCurvePrivateKey):
        print("✅ Tipo de clave: EC (Elliptic Curve)")
        curve = private_key.curve
        print(f"   Curva: {curve.name}")
        print(f"   Key size: {curve.key_size} bits")
    else:
        print(f"❌ Tipo desconocido: {type(private_key)}")
        exit(1)
        
except Exception as e:
    print(f"❌ Error cargando clave: {e}")
    exit(1)

# 2. Build signing string
print("\n2️⃣  CONSTRUYENDO SIGNING STRING")
print("-" * 70)

method = "GET"
path = "/api/v1/compute/PhysicalSummaries"
body = ""
date = formatdate(timeval=None, localtime=False, usegmt=True)
host = "intersight.com"

digest = base64.b64encode(hashlib.sha256(body.encode()).digest()).decode()

signing_string = (
    f"(request-target): {method.lower()} {path}\n"
    f"host: {host}\n"
    f"date: {date}\n"
    f"digest: SHA-256={digest}"
)

print(f"Method: {method}")
print(f"Path: {path}")
print(f"Date: {date}")
print(f"Digest: SHA-256={digest}")
print(f"\nSigning string:\n{signing_string}")

# 3. Sign with ECDSA
print("\n3️⃣  FIRMANDO CON ECDSA-SHA256")
print("-" * 70)

try:
    signature = private_key.sign(
        signing_string.encode(),
        ec.ECDSA(hashes.SHA256())
    )
    signature_b64 = base64.b64encode(signature).decode()
    
    print(f"✅ Firma generada exitosamente")
    print(f"   Longitud de firma: {len(signature)} bytes")
    print(f"   Firma (base64): {signature_b64[:60]}...")
    
except Exception as e:
    print(f"❌ Error firmando: {e}")
    exit(1)

# 4. Build Authorization header
print("\n4️⃣  CONSTRUYENDO AUTHORIZATION HEADER")
print("-" * 70)

algorithm = "ecdsa-sha256"
auth_header = (
    f'Signature keyId="{API_KEY}",'
    f'algorithm="{algorithm}",'
    f'headers="(request-target) host date digest",'
    f'signature="{signature_b64}"'
)

print(f"Algorithm: {algorithm}")
print(f"KeyId: {API_KEY}")
print(f"\nAuthorization header:")
print(f"{auth_header[:100]}...")

# 5. Prepare full headers
print("\n5️⃣  HEADERS COMPLETOS PARA REQUEST")
print("-" * 70)

headers = {
    "Host": host,
    "Date": date,
    "Digest": f"SHA-256={digest}",
    "Authorization": auth_header,
    "Accept": "application/json",
    "Content-Type": "application/json"
}

for key, value in headers.items():
    if key == "Authorization":
        print(f"{key}: {value[:80]}...")
    else:
        print(f"{key}: {value}")

# 6. Recommendations
print("\n6️⃣  RECOMENDACIONES")
print("-" * 70)

print("""
✅ La clave EC se carga correctamente
✅ La firma ECDSA-SHA256 se genera correctamente
✅ El Authorization header tiene el formato correcto

⚠️  Si sigue dando 401 Unauthorized, verifica:

1. **API Key en Intersight:**
   - Ve a https://intersight.com → Settings → API Keys
   - Verifica que el API Key esté activo
   - Verifica que tenga los permisos correctos
   - El KeyId debe coincidir exactamente

2. **Formato del API Key:**
   - Formato: <KeyId>/<ApiKeyId>/<ApiKeySecret>
   - Ejemplo: 60264b76.../685965eb.../6928d0f5...

3. **Clave privada correcta:**
   - La clave privada debe corresponder a la clave pública del API Key
   - Si regeneraste el API Key, debes descargar la nueva clave privada

4. **Probar con curl:**
   Puedes generar una firma manualmente y probar con curl.
""")

print("\n" + "="*70)
print("FIN DEL DIAGNÓSTICO")
print("="*70)







