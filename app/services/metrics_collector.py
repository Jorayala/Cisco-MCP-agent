"""
Metrics Collector for Cisco Infrastructure

This module handles fetching real historical metrics from:
- Cisco Intersight (via Apache Druid API)
- Cisco ACI (via APIC API)

It uses RSA-SHA256/ECDSA-SHA256 authentication for Intersight and basic auth for ACI.
"""

import os
import json
import logging
import httpx
import base64
import hashlib
from datetime import datetime, timedelta
from cryptography.hazmat.primitives.asymmetric import rsa, ec
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.backends import default_backend
from typing import List, Dict, Any
import numpy as np

logger = logging.getLogger(__name__)

# Intersight Configuration
INTERSIGHT_API_KEY = os.getenv("INTERSIGHT_API_KEY", "")
INTERSIGHT_SECRET_KEY = os.getenv("INTERSIGHT_SECRET_KEY", "")
INTERSIGHT_BASE_URL = os.getenv("INTERSIGHT_BASE_URL", "https://intersight.com/api/v1")

# ACI Configuration
ACI_USERNAME = os.getenv("APIC_USERNAME", "")
ACI_PASSWORD = os.getenv("APIC_PASSWORD", "")
ACI_BASE_URL = os.getenv("APIC_BASE_URL", "https://apic.example.com")

# DEMO MODE CONFIGURATION
ALLOW_DEMO_MODE = os.getenv("ALLOW_DEMO_MODE", "true").lower() == "true"
if ALLOW_DEMO_MODE:
    logger.warning("⚠️  DEMO MODE ENABLED - Will use mock data if real telemetry unavailable")


def get_intersight_auth_header(method: str, path: str, body: str = "") -> dict:
    """
    Generate Intersight authentication headers (supports both RSA and EC keys)
    
    Args:
        method: HTTP method (GET, POST, etc.)
        path: API path (e.g., /api/v1/compute/PhysicalSummaries)
        body: Request body (empty for GET)
    
    Returns:
        Dictionary with Authorization and other required headers
    """
    try:
        if not INTERSIGHT_API_KEY or not INTERSIGHT_SECRET_KEY:
            logger.error("Intersight credentials not configured")
            return {}
        
        # Parse URL to get host
        from urllib.parse import urlparse
        parsed_url = urlparse(INTERSIGHT_BASE_URL)
        host = parsed_url.netloc
        
        # Prepare signing string
        date = datetime.utcnow().strftime('%a, %d %b %Y %H:%M:%S GMT')
        
        # Compute SHA256 digest of body
        body_digest = base64.b64encode(
            hashlib.sha256(body.encode()).digest()
        ).decode()
        
        # Build signing string
        signing_string_parts = [
            f"(request-target): {method.lower()} {path}",
            f"host: {host}",
            f"date: {date}",
            f"digest: SHA-256={body_digest}"
        ]
        
        signing_string = "\n".join(signing_string_parts)
        logger.debug(f"[AUTH] Signing string:\n{signing_string}")
        
        # Load private key
        private_key = serialization.load_pem_private_key(
            INTERSIGHT_SECRET_KEY.encode(),
            password=None,
            backend=default_backend()
        )
        
        # Detect key type and sign accordingly
        if isinstance(private_key, rsa.RSAPrivateKey):
            # RSA key - use PKCS1v15 padding
            logger.info("[AUTH] Using RSA-SHA256 signature")
            signature = private_key.sign(
                signing_string.encode(),
                padding.PKCS1v15(),
                hashes.SHA256()
            )
            algorithm = "rsa-sha256"
            
        elif isinstance(private_key, ec.EllipticCurvePrivateKey):
            # EC key - use ECDSA
            logger.info("[AUTH] Using ECDSA-SHA256 signature")
            signature = private_key.sign(
                signing_string.encode(),
                ec.ECDSA(hashes.SHA256())
            )
            algorithm = "ecdsa-sha256"
            
        else:
            raise ValueError(f"Unsupported key type: {type(private_key)}")
        
        signature_b64 = base64.b64encode(signature).decode()
        
        # Build authorization header
        auth_header = (
            f'Signature keyId="{INTERSIGHT_API_KEY}",'
            f'algorithm="{algorithm}",'
            f'headers="(request-target) host date digest",'
            f'signature="{signature_b64}"'
        )
        
        headers = {
            "Host": host,
            "Date": date,
            "Digest": f"SHA-256={body_digest}",
            "Authorization": auth_header,
            "Content-Type": "application/json",
            "Accept": "application/json"
        }
        
        logger.debug(f"[AUTH] Generated headers: {json.dumps({k: v[:50] + '...' if len(v) > 50 else v for k, v in headers.items()}, indent=2)}")
        
        return headers
        
    except Exception as e:
        logger.error(f"Error generating Intersight auth headers: {str(e)}")
        import traceback
        logger.error(traceback.format_exc())
        return {}


async def get_intersight_server_cpu_history(
    server_moid: str = None,
    hours: int = 24,
    resolution: str = "5min"
) -> List[float]:
    """
    Fetch historical CPU utilization from Intersight using Druid API
    
    Args:
        server_moid: Server MOID (if None, uses first available server)
        hours: Number of hours of history
        resolution: Data resolution ('1min' or '5min')
    
    Returns:
        List of CPU utilization values
    """
    try:
        logger.info(f"Fetching CPU history for last {hours} hours at {resolution} resolution")
        
        # Calculate time range
        end_time = datetime.utcnow()
        start_time = end_time - timedelta(hours=hours)
        
        # If no server_moid provided, get first server
        if not server_moid:
            # Get servers list
            servers_path = "/compute/PhysicalSummaries"
            servers_url = f"{INTERSIGHT_BASE_URL}{servers_path}"
            headers = get_intersight_auth_header("GET", servers_path)
            
            async with httpx.AsyncClient(verify=False) as client:
                response = await client.get(servers_url, headers=headers, timeout=30.0)
                
                if response.status_code == 200:
                    data = response.json()
                    if data.get('Results') and len(data['Results']) > 0:
                        server_moid = data['Results'][0].get('Moid')
                        logger.info(f"Using server MOID: {server_moid}")
                    else:
                        raise ValueError("No servers found in Intersight")
                else:
                    raise ValueError(f"Failed to fetch servers: {response.status_code}")
        
        # Build Druid query for CPU metrics
        druid_query = {
            "dataSource": "PhysicalEntities",
            "granularity": {"type": "period", "period": "PT5M"},
            "dimensions": [],
            "aggregations": [
                {
                    "type": "doubleSum",
                    "name": "cpu_utilization",
                    "fieldName": "CpuUtilization"
                }
            ],
            "intervals": [
                f"{start_time.isoformat()}Z/{end_time.isoformat()}Z"
            ],
            "filter": {
                "type": "selector",
                "dimension": "Moid",
                "value": server_moid
            }
        }
        
        # Make request to Druid API
        druid_path = "/telemetry/GroupBys"
        druid_url = f"{INTERSIGHT_BASE_URL}{druid_path}"
        body = json.dumps(druid_query)
        headers = get_intersight_auth_header("POST", druid_path, body)
        
        async with httpx.AsyncClient(verify=False) as client:
            logger.info(f"[DRUID] Requesting CPU data from {druid_url}")
            response = await client.post(druid_url, headers=headers, content=body, timeout=30.0)
            
            logger.info(f"[DRUID] Response status: {response.status_code}")
            logger.debug(f"[DRUID] Response body: {response.text[:500]}")
            
            if response.status_code != 200:
                raise ValueError(f"Druid API error: {response.status_code} - {response.text}")
            
            results = response.json()
            
            if not results:
                error_msg = f"❌ NO TELEMETRY DATA available from Intersight for the last {hours} hours. This may indicate:\n" \
                            f"   - No data in the specified time range\n" \
                            f"   - Telemetry license not active\n" \
                            f"   - Server MOID incorrect or server not reporting metrics"
                logger.error(error_msg)
                if ALLOW_DEMO_MODE:
                    logger.warning(f"⚠️  DEMO MODE: No telemetry data from Intersight. Using synthetic data for demonstration.")
                    return _generate_mock_cpu_data(hours, resolution)
                else:
                    raise ValueError(error_msg)
            
            # Extract CPU values
            cpu_values = [float(r['event']['cpu_utilization']) for r in results]
            logger.info(f"✅ Fetched {len(cpu_values)} CPU data points from Intersight")
            return cpu_values
            
    except Exception as e:
        logger.error(f"Error fetching Intersight CPU data: {str(e)}")
        if ALLOW_DEMO_MODE:
            logger.warning(f"⚠️  DEMO MODE: Error fetching CPU data: {str(e)}. Using synthetic data.")
            return _generate_mock_cpu_data(hours, resolution)
        else:
            raise


async def get_intersight_server_memory_history(
    server_moid: str = None,
    hours: int = 24,
    resolution: str = "5min"
) -> List[float]:
    """
    Fetch historical memory utilization from Intersight using Druid API
    """
    try:
        logger.info(f"Fetching memory history for last {hours} hours at {resolution} resolution")
        
        # Calculate time range
        end_time = datetime.utcnow()
        start_time = end_time - timedelta(hours=hours)
        
        # If no server_moid provided, get first server
        if not server_moid:
            servers_path = "/compute/PhysicalSummaries"
            servers_url = f"{INTERSIGHT_BASE_URL}{servers_path}"
            headers = get_intersight_auth_header("GET", servers_path)
            
            async with httpx.AsyncClient(verify=False) as client:
                response = await client.get(servers_url, headers=headers, timeout=30.0)
                
                if response.status_code == 200:
                    data = response.json()
                    if data.get('Results') and len(data['Results']) > 0:
                        server_moid = data['Results'][0].get('Moid')
                        logger.info(f"Using server MOID: {server_moid}")
                    else:
                        raise ValueError("No servers found in Intersight")
                else:
                    raise ValueError(f"Failed to fetch servers: {response.status_code}")
        
        # Build Druid query for Memory metrics
        druid_query = {
            "dataSource": "PhysicalEntities",
            "granularity": {"type": "period", "period": "PT5M"},
            "dimensions": [],
            "aggregations": [
                {
                    "type": "doubleSum",
                    "name": "memory_utilization",
                    "fieldName": "MemoryUtilization"
                }
            ],
            "intervals": [
                f"{start_time.isoformat()}Z/{end_time.isoformat()}Z"
            ],
            "filter": {
                "type": "selector",
                "dimension": "Moid",
                "value": server_moid
            }
        }
        
        # Make request to Druid API
        druid_path = "/telemetry/GroupBys"
        druid_url = f"{INTERSIGHT_BASE_URL}{druid_path}"
        body = json.dumps(druid_query)
        headers = get_intersight_auth_header("POST", druid_path, body)
        
        async with httpx.AsyncClient(verify=False) as client:
            logger.info(f"[DRUID] Requesting Memory data from {druid_url}")
            response = await client.post(druid_url, headers=headers, content=body, timeout=30.0)
            
            logger.info(f"[DRUID] Response status: {response.status_code}")
            
            if response.status_code != 200:
                raise ValueError(f"Druid API error: {response.status_code} - {response.text}")
            
            results = response.json()
            
            if not results:
                error_msg = f"❌ NO TELEMETRY DATA available from Intersight for the last {hours} hours"
                logger.error(error_msg)
                if ALLOW_DEMO_MODE:
                    logger.warning(f"⚠️  DEMO MODE: No telemetry data from Intersight. Using synthetic data.")
                    return _generate_mock_memory_data(hours, resolution)
                else:
                    raise ValueError(error_msg)
            
            # Extract memory values
            memory_values = [float(r['event']['memory_utilization']) for r in results]
            logger.info(f"✅ Fetched {len(memory_values)} Memory data points from Intersight")
            return memory_values
            
    except Exception as e:
        logger.error(f"Error fetching Intersight Memory data: {str(e)}")
        if ALLOW_DEMO_MODE:
            logger.warning(f"⚠️  DEMO MODE: Error fetching Memory data: {str(e)}. Using synthetic data.")
            return _generate_mock_memory_data(hours, resolution)
        else:
            raise


async def get_aci_health_score_history(
    tenant: str = "common",
    hours: int = 24,
    resolution: str = "5min"
) -> List[float]:
    """
    Fetch historical health score from ACI
    
    Note: This is currently mock data as ACI API structure may vary
    """
    try:
        logger.info(f"Fetching ACI health score for tenant '{tenant}' (last {hours} hours)")
        
        # TODO: Implement real ACI health score fetching
        # For now, returning mock data
        logger.warning("⚠️  ACI health score fetching not yet implemented. Using synthetic data.")
        return _generate_mock_health_data(hours, resolution)
        
    except Exception as e:
        logger.error(f"Error fetching ACI health score: {str(e)}")
        return _generate_mock_health_data(hours, resolution)


# ===== MOCK DATA GENERATORS (for demo mode) =====

def _generate_mock_cpu_data(hours: int, resolution: str) -> List[float]:
    """Generate synthetic CPU data for demonstration"""
    points = (hours * 60) // 5  # 5-minute resolution
    np.random.seed(42)
    
    # Base pattern: periodic + noise
    t = np.linspace(0, hours, points)
    cpu = 45 + 15 * np.sin(2 * np.pi * t / 12) + np.random.normal(0, 3, points)
    cpu = np.clip(cpu, 0, 100)
    
    return cpu.tolist()


def _generate_mock_memory_data(hours: int, resolution: str) -> List[float]:
    """Generate synthetic Memory data for demonstration"""
    points = (hours * 60) // 5
    np.random.seed(43)
    
    # Base pattern: gradual increase + noise
    t = np.linspace(0, hours, points)
    memory = 60 + 10 * np.sin(2 * np.pi * t / 24) + np.random.normal(0, 2, points)
    memory = np.clip(memory, 0, 100)
    
    return memory.tolist()


def _generate_mock_health_data(hours: int, resolution: str) -> List[float]:
    """Generate synthetic health score data for demonstration"""
    points = (hours * 60) // 5
    np.random.seed(44)
    
    # Health score: generally high with occasional dips
    health = 85 + 10 * np.random.rand(points) - np.abs(np.random.normal(0, 3, points))
    health = np.clip(health, 0, 100)
    
    return health.tolist()







