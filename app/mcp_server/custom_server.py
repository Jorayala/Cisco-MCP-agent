"""
Custom MCP Server - Intersight, ACI & RAG Tools
================================================

This MCP server exposes tools for:
1. Cisco Intersight: servers, inventory, policies
2. Cisco ACI: tenants, contracts, EPGs
3. RAG: queries to the RAG system on port 8001

All tools are async and return strings for LLM processing.
"""

from mcp.server.fastmcp import FastMCP
import httpx
import logging
import os
import json
import sys
from typing import Optional, Literal
import base64
import hashlib
from datetime import datetime
from email.utils import formatdate
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa, ec
from cryptography.hazmat.backends import default_backend

# Add parent directory to path for importing services
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# Import forecasting services
from services.cts_forecaster import get_forecaster
from services import metrics_collector
from services.forecast_persistence import save_forecast

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

mcp = FastMCP("custom-agent-server")

# ===============================================================================
# CONFIGURATION - Load from environment variables
# ===============================================================================
INTERSIGHT_API_KEY = os.getenv("INTERSIGHT_API_KEY", "")
INTERSIGHT_SECRET_KEY_RAW = os.getenv("INTERSIGHT_SECRET_KEY", "")
# Fix for literal \n in environment variable - replace with actual newlines
INTERSIGHT_SECRET_KEY = INTERSIGHT_SECRET_KEY_RAW.replace('\\n', '\n') if INTERSIGHT_SECRET_KEY_RAW else ""
# Ensure BASE_URL includes /api/v1
_base_url = os.getenv("INTERSIGHT_BASE_URL", "https://intersight.com")
INTERSIGHT_BASE_URL = _base_url if "/api/v1" in _base_url else f"{_base_url}/api/v1"

ACI_USERNAME = os.getenv("APIC_USERNAME", "")
ACI_PASSWORD = os.getenv("APIC_PASSWORD", "")
ACI_BASE_URL = os.getenv("APIC_BASE_URL", "https://10.96.253.245")

# Global variable to store ACI auth token
_aci_token = None

RAG_SERVER_URL = os.getenv("RAG_SERVER_URL", "http://localhost:8001")

# MCP Server configuration
MCP_TRANSPORT = os.getenv("MCP_TRANSPORT", "stdio")  # Options: "stdio" or "http"
MCP_HTTP_HOST = os.getenv("MCP_HTTP_HOST", "0.0.0.0")
MCP_HTTP_PORT = int(os.getenv("MCP_HTTP_PORT", "8003"))  # Changed to 8003 to avoid conflict with backend on 8000 and 8002


# ===============================================================================
# AUTHENTICATION HELPERS
# ===============================================================================

def get_intersight_auth_header(method: str, path: str, body: str = "") -> dict:
    """
    Generate Intersight authentication headers with RSA or EC signature.
    Supports both RSA and EC (Elliptic Curve) private keys.
    Compatible with Intersight SDK signing scheme.
    
    Args:
        method: HTTP method (GET, POST, etc.)
        path: API path (e.g., /api/v1/compute/PhysicalSummaries)
        body: Request body (empty for GET)
    
    Returns:
        dict: Headers including Authorization signature
    """
    try:
        # Prepare the signing components
        date = formatdate(timeval=None, localtime=False, usegmt=True)
        host = "intersight.com"
        
        # Calculate SHA256 digest of body
        if body:
            digest = base64.b64encode(hashlib.sha256(body.encode()).digest()).decode()
        else:
            digest = base64.b64encode(hashlib.sha256(b'').digest()).decode()
        
        # Build signing string with HOST header (required by Intersight)
        # Order matters: (request-target), host, date, digest
        signing_string = (
            f"(request-target): {method.lower()} {path}\n"
            f"host: {host}\n"
            f"date: {date}\n"
            f"digest: SHA-256={digest}"
        )
        
        logger.info(f"[AUTH] Signing string prepared for {method} {path}")
        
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
        
        # Build authorization header - must include 'host' in headers list
        auth_header = (
            f'Signature keyId="{INTERSIGHT_API_KEY}",'
            f'algorithm="{algorithm}",'
            f'headers="(request-target) host date digest",'
            f'signature="{signature_b64}"'
        )
        
        return {
            "Host": host,
            "Date": date,
            "Digest": f"SHA-256={digest}",
            "Authorization": auth_header,
            "Accept": "application/json",
            "Content-Type": "application/json"
        }
    except Exception as e:
        logger.error(f"Error generating Intersight auth headers: {str(e)}")
        import traceback
        logger.error(traceback.format_exc())
        return {}


async def get_aci_auth_token() -> Optional[str]:
    """
    Authenticate to ACI APIC and get auth token.
    
    Returns:
        str: Authentication token cookie or None on failure
    """
    global _aci_token
    
    try:
        # Login payload
        payload = {
            "aaaUser": {
                "attributes": {
                    "name": ACI_USERNAME,
                    "pwd": ACI_PASSWORD
                }
            }
        }
        
        async with httpx.AsyncClient(verify=False, timeout=30.0) as client:
            response = await client.post(
                f"{ACI_BASE_URL}/api/aaaLogin.json",
                json=payload
            )
            response.raise_for_status()
            data = response.json()
            
            # Extract token from response
            token = data.get("imdata", [{}])[0].get("aaaLogin", {}).get("attributes", {}).get("token")
            if token:
                _aci_token = token
                logger.info("ACI authentication successful")
                return token
            else:
                logger.error("No token in ACI login response")
                return None
                
    except Exception as e:
        logger.error(f"Error authenticating to ACI: {str(e)}")
        return None


async def aci_api_call(endpoint: str) -> dict:
    """
    Make authenticated API call to ACI APIC.
    
    Args:
        endpoint: API endpoint path (e.g., /api/class/fvTenant.json)
    
    Returns:
        dict: JSON response from APIC
    """
    global _aci_token
    
    # Get or refresh token
    if not _aci_token:
        _aci_token = await get_aci_auth_token()
    
    if not _aci_token:
        raise Exception("Failed to authenticate to ACI")
    
    try:
        async with httpx.AsyncClient(verify=False, timeout=30.0) as client:
            response = await client.get(
                f"{ACI_BASE_URL}{endpoint}",
                cookies={"APIC-cookie": _aci_token}
            )
            
            # If unauthorized, refresh token and retry once
            if response.status_code == 403:
                logger.info("ACI token expired, refreshing...")
                _aci_token = await get_aci_auth_token()
                response = await client.get(
                    f"{ACI_BASE_URL}{endpoint}",
                    cookies={"APIC-cookie": _aci_token}
                )
            
            response.raise_for_status()
            return response.json()
            
    except Exception as e:
        logger.error(f"Error calling ACI API: {str(e)}")
        raise


# ===============================================================================
# INTERSIGHT TOOLS
# ===============================================================================

@mcp.tool()
async def get_intersight_servers(filter_query: Optional[str] = None) -> str:
    """
    Get list of servers from Cisco Intersight.
    
    Use this tool to retrieve information about physical servers in Intersight.
    You can optionally filter results.
    
    Args:
        filter_query (str, optional): Filter string (e.g., "Model eq 'UCSC-C220-M5SX'")
    
    Returns:
        str: JSON string with server information including count and details
    
    Example:
        - "How many servers do we have?" -> get_intersight_servers()
        - "Show me C220 servers" -> get_intersight_servers("Model eq 'UCSC-C220'")
    """
    try:
        logger.info(f"Fetching Intersight servers with filter: {filter_query}")
        
        # Check if credentials are configured
        if not INTERSIGHT_API_KEY or not INTERSIGHT_SECRET_KEY:
            logger.warning("Intersight credentials not configured, returning mock data")
            mock_data = {
                "count": 15,
                "servers": [
                    {"name": "UCS-Server-01", "model": "UCSC-C220-M5SX", "serial": "FCH2108V1J0", "status": "OK"},
                    {"name": "UCS-Server-02", "model": "UCSC-C240-M5L", "serial": "FCH2108V1J1", "status": "OK"},
                    {"name": "UCS-Server-03", "model": "UCSC-C220-M5SX", "serial": "FCH2108V1J2", "status": "Warning"},
                ]
            }
            return json.dumps(mock_data, indent=2)
        
        # Build URL and path for signature
        path = "/api/v1/compute/PhysicalSummaries"
        url = f"{INTERSIGHT_BASE_URL}/compute/PhysicalSummaries"
        
        # Add filter if provided
        if filter_query:
            url += f"?$filter={filter_query}"
            path += f"?$filter={filter_query}"
        
        # Generate auth headers
        headers = get_intersight_auth_header("GET", path)
        
        if not headers:
            raise Exception("Failed to generate Intersight authentication headers")
        
        # Make API call
        async with httpx.AsyncClient(timeout=30.0, verify=True) as client:
            response = await client.get(url, headers=headers)
            response.raise_for_status()
            data = response.json()
            
            # Parse response
            servers = []
            for item in data.get("Results", []):
                servers.append({
                    "name": item.get("Name", ""),
                    "model": item.get("Model", ""),
                    "serial": item.get("Serial", ""),
                    "status": item.get("OperPowerState", ""),
                    "moid": item.get("Moid", "")
                })
            
            result = {
                "count": len(servers),
                "servers": servers
            }
            
            return json.dumps(result, indent=2)
            
    except Exception as e:
        logger.error(f"Error fetching Intersight servers: {str(e)}")
        return f"Error: Could not retrieve server information - {str(e)}"


@mcp.tool()
async def get_intersight_policies(policy_type: Optional[str] = None) -> str:
    """
    Get policies from Cisco Intersight.
    
    Retrieves configuration policies from Intersight. Useful for understanding
    system configuration and compliance.
    
    Args:
        policy_type (str, optional): Type of policy (e.g., "boot", "bios", "network")
    
    Returns:
        str: JSON string with policy information
    
    Example:
        - "What boot policies exist?" -> get_intersight_policies("boot")
        - "List all policies" -> get_intersight_policies()
    """
    try:
        logger.info(f"Fetching Intersight policies of type: {policy_type}")
        
        # Check if credentials are configured
        if not INTERSIGHT_API_KEY or not INTERSIGHT_SECRET_KEY:
            logger.warning("Intersight credentials not configured, returning mock data")
            mock_policies = {
                "count": 8,
                "policies": [
                    {"name": "Boot-Policy-01", "type": "boot", "description": "Standard boot configuration"},
                    {"name": "BIOS-Performance", "type": "bios", "description": "High performance BIOS settings"},
                    {"name": "Network-Policy-Prod", "type": "network", "description": "Production network config"},
                ]
            }
            if policy_type:
                filtered = [p for p in mock_policies["policies"] if p["type"] == policy_type]
                mock_policies["policies"] = filtered
                mock_policies["count"] = len(filtered)
            return json.dumps(mock_policies, indent=2)
        
        # Build URL - Use Search API to find policies (policy/Policies endpoint doesn't exist)
        # According to Intersight docs, use: /api/v1/search/SearchItems with filter for policy.AbstractPolicy
        import urllib.parse
        
        # Build the search filter
        filter_param = "(IndexMotypes eq 'policy.AbstractPolicy')"
        if policy_type:
            # Add additional filter for specific policy type
            filter_param = f"(IndexMotypes eq 'policy.AbstractPolicy') and contains(ObjectType,'{policy_type}')"
        
        encoded_filter = urllib.parse.quote(filter_param)
        path = f"/api/v1/search/SearchItems?$filter={encoded_filter}&$top=50"
        url = f"https://intersight.com{path}"
        
        # Generate auth headers - path should include query params for signature
        headers = get_intersight_auth_header("GET", path)
        
        if not headers:
            raise Exception("Failed to generate Intersight authentication headers")
        
        # Make API call
        async with httpx.AsyncClient(timeout=30.0, verify=True) as client:
            response = await client.get(url, headers=headers)
            response.raise_for_status()
            data = response.json()
            
            # Parse response from Search API
            policies = []
            for item in data.get("Results", []):
                policy_name = item.get("Name", "")
                policy_class = item.get("ObjectType", "")
                
                # Filter by type if specified (additional local filter)
                if policy_type and policy_type.lower() not in policy_class.lower():
                    continue
                
                policies.append({
                    "name": policy_name,
                    "type": policy_class,
                    "description": item.get("Description", "N/A"),
                    "moid": item.get("Moid", "")
                })
            
            result = {
                "count": len(policies),
                "policies": policies
            }
            
            return json.dumps(result, indent=2)
            
    except Exception as e:
        logger.error(f"Error fetching Intersight policies: {str(e)}")
        return f"Error: Could not retrieve policy information - {str(e)}"


@mcp.tool()
async def get_intersight_alarms(severity: Optional[str] = None) -> str:
    """
    Get active alarms and alerts from Cisco Intersight.
    
    Retrieves current alarms to help monitor system health.
    
    Args:
        severity (str, optional): Filter by severity ("Critical", "Warning", "Info")
    
    Returns:
        str: JSON string with alarm information
    
    Example:
        - "Are there any critical alarms?" -> get_intersight_alarms("Critical")
        - "Show all alarms" -> get_intersight_alarms()
    """
    try:
        logger.info(f"Fetching Intersight alarms with severity: {severity}")
        
        # Check if credentials are configured
        if not INTERSIGHT_API_KEY or not INTERSIGHT_SECRET_KEY:
            logger.warning("Intersight credentials not configured, returning mock data")
            mock_alarms = {
                "count": 3,
                "alarms": [
                    {"id": "ALM001", "severity": "Warning", "description": "High temperature on Server-03", "timestamp": "2025-11-13T10:30:00Z"},
                    {"id": "ALM002", "severity": "Critical", "description": "Disk failure on Server-07", "timestamp": "2025-11-13T09:15:00Z"},
                    {"id": "ALM003", "severity": "Info", "description": "Firmware update available", "timestamp": "2025-11-13T08:00:00Z"},
                ]
            }
            if severity:
                filtered = [a for a in mock_alarms["alarms"] if a["severity"] == severity]
                mock_alarms["alarms"] = filtered
                mock_alarms["count"] = len(filtered)
            return json.dumps(mock_alarms, indent=2)
        
        # Build URL - Get all alarms first, filter locally
        path = "/api/v1/cond/Alarms"
        url = f"{INTERSIGHT_BASE_URL}/cond/Alarms"
        
        # Note: Intersight API filtering can be restrictive on alarms endpoint
        # Better to fetch all and filter in code
        
        # Generate auth headers - path WITHOUT query parameters
        headers = get_intersight_auth_header("GET", path)
        
        if not headers:
            raise Exception("Failed to generate Intersight authentication headers")
        
        # Make API call
        async with httpx.AsyncClient(timeout=30.0, verify=True) as client:
            response = await client.get(url, headers=headers)
            response.raise_for_status()
            data = response.json()
            
            # Parse response
            alarms = []
            for item in data.get("Results", []):
                alarm_severity = item.get("Severity", "")
                
                # Filter by severity if specified
                if severity and severity != alarm_severity:
                    continue
                    
                alarms.append({
                    "id": item.get("Moid", ""),
                    "severity": alarm_severity,
                    "description": item.get("Description", ""),
                    "timestamp": item.get("CreationTime", ""),
                    "code": item.get("Code", "")
                })
            
            result = {
                "count": len(alarms),
                "alarms": alarms[:10] if len(alarms) > 10 else alarms  # Limit to 10 for readability
            }
            
            if severity:
                result["filter_applied"] = f"Severity={severity}"
            
            return json.dumps(result, indent=2)
            
    except Exception as e:
        logger.error(f"Error fetching Intersight alarms: {str(e)}")
        return f"Error: Could not retrieve alarm information - {str(e)}"


# ===============================================================================
# ACI TOOLS
# ===============================================================================

@mcp.tool()
async def get_aci_tenants() -> str:
    """
    Get list of tenants from Cisco ACI.
    
    Retrieves all tenants configured in the ACI fabric. Tenants are the top-level
    organizational units in ACI.
    
    Returns:
        str: JSON string with tenant information including count and names
    
    Example:
        - "How many tenants are in ACI?" -> get_aci_tenants()
        - "List all tenants" -> get_aci_tenants()
    """
    try:
        logger.info("Fetching ACI tenants")
        
        # Call ACI API
        data = await aci_api_call("/api/class/fvTenant.json")
        
        # Parse response
        tenants = []
        for item in data.get("imdata", []):
            tenant_attrs = item.get("fvTenant", {}).get("attributes", {})
            tenants.append({
                "name": tenant_attrs.get("name", ""),
                "description": tenant_attrs.get("descr", ""),
                "dn": tenant_attrs.get("dn", "")
            })
        
        result = {
            "count": len(tenants),
            "tenants": tenants
        }
        
        return json.dumps(result, indent=2)
        
    except Exception as e:
        logger.error(f"Error fetching ACI tenants: {str(e)}")
        return f"Error: Could not retrieve tenant information - {str(e)}"


@mcp.tool()
async def get_aci_contracts(tenant: Optional[str] = None) -> str:
    """
    Get contracts from Cisco ACI.
    
    Retrieves contracts that define communication policies between EPGs.
    
    Args:
        tenant (str, optional): Tenant name to filter contracts
    
    Returns:
        str: JSON string with contract information
    
    Example:
        - "What contracts exist in Production tenant?" -> get_aci_contracts("Production")
        - "List all contracts" -> get_aci_contracts()
    """
    try:
        logger.info(f"Fetching ACI contracts for tenant: {tenant}")
        
        # Build query with optional tenant filter
        if tenant:
            endpoint = f"/api/node/mo/uni/tn-{tenant}.json?query-target=children&target-subtree-class=vzBrCP"
        else:
            endpoint = "/api/class/vzBrCP.json"
        
        data = await aci_api_call(endpoint)
        
        # Parse response
        contracts = []
        for item in data.get("imdata", []):
            contract_attrs = item.get("vzBrCP", {}).get("attributes", {})
            dn = contract_attrs.get("dn", "")
            tenant_name = dn.split("/")[1].replace("tn-", "") if "/" in dn else "unknown"
            
            contracts.append({
                "name": contract_attrs.get("name", ""),
                "tenant": tenant_name,
                "description": contract_attrs.get("descr", ""),
                "dn": dn
            })
        
        result = {
            "count": len(contracts),
            "contracts": contracts
        }
        
        return json.dumps(result, indent=2)
        
    except Exception as e:
        logger.error(f"Error fetching ACI contracts: {str(e)}")
        return f"Error: Could not retrieve contract information - {str(e)}"


@mcp.tool()
async def get_aci_epgs(tenant: Optional[str] = None) -> str:
    """
    Get Endpoint Groups (EPGs) from Cisco ACI.
    
    Retrieves EPGs which are collections of endpoints with common policy requirements.
    
    Args:
        tenant (str, optional): Tenant name to filter EPGs
    
    Returns:
        str: JSON string with EPG information
    
    Example:
        - "Show EPGs in Production" -> get_aci_epgs("Production")
        - "List all EPGs" -> get_aci_epgs()
    """
    try:
        logger.info(f"Fetching ACI EPGs for tenant: {tenant}")
        
        # Build query with optional tenant filter
        if tenant:
            endpoint = f"/api/node/mo/uni/tn-{tenant}.json?query-target=subtree&target-subtree-class=fvAEPg"
        else:
            endpoint = "/api/class/fvAEPg.json"
        
        data = await aci_api_call(endpoint)
        
        # Parse response
        epgs = []
        for item in data.get("imdata", []):
            epg_attrs = item.get("fvAEPg", {}).get("attributes", {})
            dn = epg_attrs.get("dn", "")
            
            # Parse DN to extract tenant and app profile
            # DN format: uni/tn-{tenant}/ap-{app}/epg-{epg}
            parts = dn.split("/")
            tenant_name = parts[1].replace("tn-", "") if len(parts) > 1 else "unknown"
            app_profile = parts[2].replace("ap-", "") if len(parts) > 2 else "unknown"
            
            epgs.append({
                "name": epg_attrs.get("name", ""),
                "tenant": tenant_name,
                "app_profile": app_profile,
                "description": epg_attrs.get("descr", ""),
                "dn": dn
            })
        
        result = {
            "count": len(epgs),
            "epgs": epgs
        }
        
        return json.dumps(result, indent=2)
        
    except Exception as e:
        logger.error(f"Error fetching ACI EPGs: {str(e)}")
        return f"Error: Could not retrieve EPG information - {str(e)}"


@mcp.tool()
async def get_aci_health_score() -> str:
    """
    Get overall health score of the ACI fabric.
    
    Returns the health status of the ACI fabric including overall score and
    component health.
    
    Returns:
        str: JSON string with health information
    
    Example:
        - "What is the ACI fabric health?" -> get_aci_health_score()
        - "Is the network healthy?" -> get_aci_health_score()
    """
    try:
        logger.info("Fetching ACI fabric health")
        
        # Get fabric health
        fabric_data = await aci_api_call("/api/node/mo/topology/HDfabricOverallHealth5min-0.json")
        
        # Get fault summary
        fault_data = await aci_api_call("/api/class/faultSummary.json")
        
        # Parse fabric health
        fabric_health = fabric_data.get("imdata", [{}])[0].get("fabricOverallHealthHist5min", {}).get("attributes", {})
        overall_score = int(fabric_health.get("healthAvg", 0))
        
        # Count faults by severity
        critical_faults = 0
        major_faults = 0
        minor_faults = 0
        
        for item in fault_data.get("imdata", []):
            fault_attrs = item.get("faultSummary", {}).get("attributes", {})
            critical_faults += int(fault_attrs.get("crit", 0))
            major_faults += int(fault_attrs.get("maj", 0))
            minor_faults += int(fault_attrs.get("minor", 0))
        
        # Determine status
        if overall_score >= 90:
            status = "Healthy"
        elif overall_score >= 75:
            status = "Fair"
        else:
            status = "Poor"
        
        result = {
            "overall_score": overall_score,
            "status": status,
            "faults": {
                "critical": critical_faults,
                "major": major_faults,
                "minor": minor_faults,
                "total": critical_faults + major_faults + minor_faults
            },
            "timestamp": fabric_health.get("repIntvEnd", "")
        }
        
        return json.dumps(result, indent=2)
        
    except Exception as e:
        logger.error(f"Error fetching ACI health: {str(e)}")
        return f"Error: Could not retrieve health information - {str(e)}"


# ===============================================================================
# RAG TOOL - Integration with external RAG server on port 8001
# ===============================================================================

@mcp.tool()
async def ask_rag(question: str) -> str:
    """
    Query the RAG (Retrieval-Augmented Generation) system for documentation.
    
    Use this tool when you need to search through technical documentation,
    specifically for Cisco Intersight documentation. The RAG system will search
    through indexed documents and return relevant information.
    
    Args:
        question (str): The question to ask the RAG system
    
    Returns:
        str: Answer from the RAG system based on indexed documentation
    
    Example:
        - "How do I configure boot policies in Intersight?" -> ask_rag("How do I configure boot policies?")
        - "What is Intersight authentication?" -> ask_rag("What is Intersight authentication?")
    """
    try:
        logger.info(f"Querying RAG system with question: {question}")
        
        async with httpx.AsyncClient(timeout=60.0) as client:
            # Call the RAG server on port 8001
            response = await client.post(
                f"{RAG_SERVER_URL}/ask_rag",
                json={"question": question}
            )
            response.raise_for_status()
            data = response.json()
            
            # Extract the answer from the response
            if "answer" in data:
                return data["answer"]
            else:
                return json.dumps(data, indent=2)
                
    except httpx.HTTPError as e:
        logger.error(f"HTTP error querying RAG system: {str(e)}")
        return f"Error: Could not connect to RAG system - {str(e)}"
    except Exception as e:
        logger.error(f"Error querying RAG system: {str(e)}")
        return f"Error: Could not retrieve answer from RAG system - {str(e)}"


# ===============================================================================
# UTILITY TOOLS
# ===============================================================================

@mcp.tool()
async def get_system_summary() -> str:
    """
    Get a complete summary of all systems (Intersight, ACI, RAG status).
    
    Provides a high-level overview of all monitored systems in one call.
    Useful for getting a quick status check.
    
    Returns:
        str: JSON string with summary of all systems
    
    Example:
        - "Give me a system overview" -> get_system_summary()
        - "What's the overall status?" -> get_system_summary()
    """
    try:
        logger.info("Generating system summary")
        
        summary = {
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "aci": {},
            "rag": {}
        }
        
        # Get ACI information
        try:
            tenants_data = await aci_api_call("/api/class/fvTenant.json")
            epgs_data = await aci_api_call("/api/class/fvAEPg.json")
            fabric_data = await aci_api_call("/api/node/mo/topology/HDfabricOverallHealth5min-0.json")
            fault_data = await aci_api_call("/api/class/faultSummary.json")
            
            fabric_health = fabric_data.get("imdata", [{}])[0].get("fabricOverallHealthHist5min", {}).get("attributes", {})
            health_score = int(fabric_health.get("healthAvg", 0))
            
            # Count critical faults
            critical_faults = 0
            for item in fault_data.get("imdata", []):
                critical_faults += int(item.get("faultSummary", {}).get("attributes", {}).get("crit", 0))
            
            summary["aci"] = {
                "tenants": len(tenants_data.get("imdata", [])),
                "epgs": len(epgs_data.get("imdata", [])),
                "health_score": health_score,
                "critical_faults": critical_faults,
                "status": "Healthy" if health_score >= 90 else "Fair" if health_score >= 75 else "Poor"
            }
        except Exception as e:
            logger.error(f"Error getting ACI summary: {str(e)}")
            summary["aci"] = {"status": "Error", "message": str(e)}
        
        # Check RAG status
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(f"{RAG_SERVER_URL}/health")
                summary["rag"] = {
                    "status": "Online" if response.status_code == 200 else "Offline",
                    "endpoint": RAG_SERVER_URL
                }
        except Exception:
            summary["rag"] = {"status": "Offline", "endpoint": RAG_SERVER_URL}
        
        return json.dumps(summary, indent=2)
        
    except Exception as e:
        logger.error(f"Error generating system summary: {str(e)}")
        return f"Error: Could not generate system summary - {str(e)}"


@mcp.tool()
async def create_tenant(tenant_name: str, description: str = "") -> str:
    """
    Creates a new tenant in Cisco APIC (ACI).
    
    Creates a new tenant in the ACI fabric. A tenant is a top-level container 
    for application policies and network configurations.
    
    Args:
        tenant_name (str): The name of the tenant to create.
        description (str): Optional description for the tenant.
    
    Returns:
        str: Result of the tenant creation operation.
    
    Example:
        - "Create a tenant called Production" -> create_tenant("Production", "Production environment")
        - "Add a new tenant named TestLab" -> create_tenant("TestLab", "Testing environment")
    """
    logger.info(f"🔧 [CREATE] Creating tenant: {tenant_name}")
    
    # Authenticate with ACI
    token = await get_aci_auth_token()
    if not token:
        error_msg = "❌ Unable to authenticate with ACI. Check APIC_USERNAME and APIC_PASSWORD in .env file. DO NOT RETRY."
        logger.error(error_msg)
        return error_msg
    
    # Create tenant payload following APIC REST API structure
    tenant_payload = {
        "fvTenant": {
            "attributes": {
                "dn": f"uni/tn-{tenant_name}",
                "name": tenant_name,
                "descr": description,
                "status": "created,modified"
            },
            "children": []
        }
    }
    
    url = f"{ACI_BASE_URL}/api/node/mo/uni.json"
    
    try:
        async with httpx.AsyncClient(verify=False, timeout=10.0) as client:
            response = await client.post(
                url,
                json=tenant_payload,
                cookies={"APIC-cookie": token}
            )
            response.raise_for_status()
            
            logger.info(f"✅ Successfully created tenant: {tenant_name}")
            return f"✅ Tenant '{tenant_name}' created successfully. Description: {description}"
            
    except httpx.HTTPStatusError as e:
        error_msg = f"❌ APIC returned error {e.response.status_code}: {e.response.text}. DO NOT RETRY - contact administrator."
        logger.error(error_msg)
        return error_msg
    except httpx.RequestError as e:
        error_msg = f"❌ Network error connecting to APIC: {str(e)}. Check ACI_BASE_URL configuration. DO NOT RETRY."
        logger.error(error_msg)
        return error_msg
    except Exception as e:
        error_msg = f"❌ Unexpected error creating tenant: {str(e)}. DO NOT RETRY - contact administrator."
        logger.error(error_msg)
        return error_msg


@mcp.tool()
async def create_intersight_server_profile(
    profile_name: str, 
    organization_name: str, 
    description: str = ""
) -> str:
    """
    Creates a new server profile in Cisco Intersight.
    
    Creates a new server profile in Intersight. A server profile defines 
    the configuration and policies to be applied to a physical server.
    
    Args:
        profile_name (str): The name of the server profile to create.
        organization_name (str): The organization where the profile will be created.
        description (str): Optional description for the server profile.
    
    Returns:
        str: Result of the server profile creation operation.
    
    Example:
        - "Create a server profile named WebServer01 in default org" -> 
          create_intersight_server_profile("WebServer01", "default", "Web server profile")
        - "Add a new server profile called DBServer in Production" ->
          create_intersight_server_profile("DBServer", "Production", "Database server")
    """
    logger.info(f"🔧 [CREATE] Creating server profile: {profile_name} in org: {organization_name}")
    
    # Check credentials first
    if not INTERSIGHT_API_KEY or not INTERSIGHT_SECRET_KEY:
        error_msg = "❌ Intersight credentials not configured. Check INTERSIGHT_API_KEY and INTERSIGHT_SECRET_KEY in .env file. DO NOT RETRY."
        logger.error(error_msg)
        return error_msg
    
    try:
        # First, get the organization MOID (fetch all orgs and filter locally)
        path = "/api/v1/organization/Organizations"
        headers = get_intersight_auth_header("GET", path)
        
        url = f"{INTERSIGHT_BASE_URL}/organization/Organizations"
        async with httpx.AsyncClient(verify=True, timeout=10.0) as client:
            response = await client.get(url, headers=headers)
            response.raise_for_status()
            org_data = response.json()
        
        if not org_data.get('Results'):
            error_msg = "❌ No organizations found in Intersight. DO NOT RETRY - contact administrator."
            logger.error(error_msg)
            return error_msg
        
        # Filter organizations locally (avoid auth issues with query params)
        matching_orgs = [
            org for org in org_data['Results'] 
            if org.get('Name') == organization_name
        ]
        
        if not matching_orgs:
            available_orgs = [org.get('Name', 'Unknown') for org in org_data['Results']]
            error_msg = f"❌ Organization '{organization_name}' not found. Available: {', '.join(available_orgs)}. DO NOT RETRY - specify correct organization."
            logger.error(error_msg)
            return error_msg
        
        org_moid = matching_orgs[0]['Moid']
        logger.info(f"Found organization MOID: {org_moid}")
        
        # Create server profile payload
        profile_payload = {
            "Name": profile_name,
            "Description": description,
            "Organization": {
                "Moid": org_moid,
                "ObjectType": "organization.Organization"
            },
            "ObjectType": "server.Profile"
        }
        
        # Make POST request to create profile
        path = "/api/v1/server/Profiles"
        body = json.dumps(profile_payload)
        headers = get_intersight_auth_header("POST", path, body)
        
        url = f"{INTERSIGHT_BASE_URL}/server/Profiles"
        async with httpx.AsyncClient(verify=True, timeout=10.0) as client:
            response = await client.post(url, headers=headers, content=body)
            response.raise_for_status()
            result = response.json()
        
        logger.info(f"✅ Successfully created server profile: {profile_name}")
        return f"✅ Server profile '{profile_name}' created successfully in organization '{organization_name}'. Description: {description}"
        
    except httpx.HTTPStatusError as e:
        error_msg = f"❌ Intersight returned error {e.response.status_code}: {e.response.text}. DO NOT RETRY - contact administrator."
        logger.error(error_msg)
        return error_msg
    except Exception as e:
        error_msg = f"❌ Error creating server profile: {str(e)}. DO NOT RETRY - contact administrator."
        logger.error(error_msg)
        import traceback
        logger.error(traceback.format_exc())
        return error_msg


# ===============================================================================
# FORECASTING TOOLS - Cisco Time Series Model Integration
# ===============================================================================

@mcp.tool()
async def forecast_resource_usage(
    resource_type: Literal["cpu", "memory", "health_score"],
    horizon_hours: int = 2
) -> str:
    """
    Forecast future resource usage using the Cisco Time Series Model.
    
    Predicts future CPU, memory, or health score trends based on historical data.
    Uses real telemetry from Intersight/ACI when available, or demo data otherwise.
    Provides SLO violation warnings and time-to-violation estimates.
    
    Args:
        resource_type: Type of resource to forecast ('cpu', 'memory', 'health_score')
        horizon_hours: Forecast horizon in hours (1-10), default 2 hours
    
    Returns:
        str: JSON string with forecast results, SLO analysis, and recommendations
    
    Example:
        - "Predict CPU for next 2 hours" -> forecast_resource_usage("cpu", 2)
        - "What will memory be in 4 hours?" -> forecast_resource_usage("memory", 4)
    """
    logger.info(f"🔮 [FORECAST] Predicting {resource_type} for {horizon_hours} hours")
    
    try:
        # Get forecaster instance
        forecaster = get_forecaster()
        
        # Fetch historical data
        if resource_type == "cpu":
            history = await metrics_collector.get_intersight_server_cpu_history(hours=24)
            unit = "%"
            slo_threshold = 80.0
        elif resource_type == "memory":
            history = await metrics_collector.get_intersight_server_memory_history(hours=24)
            unit = "%"
            slo_threshold = 85.0
        elif resource_type == "health_score":
            history = await metrics_collector.get_aci_health_score_history(hours=24)
            unit = ""
            slo_threshold = 75.0
        else:
            return f"❌ Invalid resource_type: {resource_type}. Must be 'cpu', 'memory', or 'health_score'."
        
        logger.info(f"📊 Historical data: {len(history)} points")
        
        # Generate forecast
        horizon_points = (horizon_hours * 60) // 5  # 5-minute resolution
        forecast = await forecaster.forecast(history, horizon=horizon_points)
        
        # Extract forecast details
        mean_forecast = forecast['mean']
        current_value = history[-1]
        predicted_value_end = mean_forecast[-1]
        model_version = forecast.get('model_version', 'unknown')
        
        # Check if using demo mode
        is_mock = metrics_collector.ALLOW_DEMO_MODE
        
        # SLO Analysis
        will_violate = predicted_value_end > slo_threshold
        time_to_violation = None
        
        if will_violate:
            # Find when violation occurs
            for i, val in enumerate(mean_forecast):
                if val > slo_threshold:
                    time_to_violation = i * 5  # minutes
                    break
        
        # Build analysis
        analysis = {
            "resource_type": resource_type,
            "horizon_hours": horizon_hours,
            "current_value": round(current_value, 2),
            "predicted_value": round(predicted_value_end, 2),
            "unit": unit,
            "trend": "increasing" if predicted_value_end > current_value else "decreasing",
            "change_percent": round(((predicted_value_end - current_value) / current_value) * 100, 2),
            "slo_analysis": {
                "threshold": slo_threshold,
                "will_violate": will_violate,
                "time_to_violation_minutes": time_to_violation,
                "severity": "high" if will_violate else "normal"
            },
            "model": {
                "version": model_version,
                "is_demo_mode": is_mock
            },
            "recommendation": (
                f"⚠️  WARNING: {resource_type.upper()} is predicted to exceed SLO threshold ({slo_threshold}{unit}) in {time_to_violation} minutes!"
                if will_violate
                else f"✅ {resource_type.upper()} is predicted to stay within safe limits."
            )
        }
        
        # Save to database
        await save_forecast(
            resource_type=resource_type,
            horizon_hours=horizon_hours,
            current_value=current_value,
            predicted_value=predicted_value_end,
            mean_forecast=mean_forecast,
            quantiles=forecast.get('quantiles', {}),
            slo_threshold=slo_threshold,
            will_violate=will_violate,
            time_to_violation_minutes=time_to_violation,
            model_version=model_version,
            is_mock=is_mock,
            raw_response=json.dumps(forecast)
        )
        
        logger.info(f"✅ Forecast generated: {resource_type} will be {predicted_value_end:.2f}{unit} in {horizon_hours}h")
        
        return json.dumps(analysis, indent=2)
        
    except Exception as e:
        error_msg = f"❌ Error generating forecast: {str(e)}"
        logger.error(error_msg)
        import traceback
        logger.error(traceback.format_exc())
        return error_msg


@mcp.tool()
async def detect_anomaly_mcp(
    resource_type: Literal["cpu", "memory", "health_score"],
    hours_back: int = 24,
    threshold: float = 3.0
) -> str:
    """
    Detect anomalies in resource usage patterns.
    
    Analyzes historical data to identify unusual behavior that may indicate issues.
    Uses statistical analysis (z-score) to flag anomalous values.
    
    Args:
        resource_type: Type of resource to analyze ('cpu', 'memory', 'health_score')
        hours_back: Number of hours of history to analyze (default 24)
        threshold: Z-score threshold for anomaly detection (default 3.0)
    
    Returns:
        str: JSON string with anomaly detection results and severity
    
    Example:
        - "Are there any anomalies in CPU?" -> detect_anomaly_mcp("cpu", 24, 3.0)
        - "Check for weird memory behavior" -> detect_anomaly_mcp("memory", 48, 2.5)
    """
    logger.info(f"🔍 [ANOMALY] Analyzing {resource_type} for last {hours_back} hours")
    
    try:
        # Get forecaster instance
        forecaster = get_forecaster()
        
        # Fetch historical data
        if resource_type == "cpu":
            history = await metrics_collector.get_intersight_server_cpu_history(hours=hours_back)
        elif resource_type == "memory":
            history = await metrics_collector.get_intersight_server_memory_history(hours=hours_back)
        elif resource_type == "health_score":
            history = await metrics_collector.get_aci_health_score_history(hours=hours_back)
        else:
            return f"❌ Invalid resource_type: {resource_type}"
        
        logger.info(f"📊 Analyzing {len(history)} data points")
        
        # Detect anomalies
        result = await forecaster.detect_anomalies(history, threshold=threshold)
        
        anomaly_count = result['anomaly_count']
        anomaly_indices = result['anomalies']
        
        # Build analysis
        analysis = {
            "resource_type": resource_type,
            "hours_analyzed": hours_back,
            "total_points": len(history),
            "anomaly_count": anomaly_count,
            "anomaly_percentage": round((anomaly_count / len(history)) * 100, 2),
            "threshold": threshold,
            "severity": (
                "critical" if anomaly_count > 10 else
                "warning" if anomaly_count > 3 else
                "normal"
            ),
            "message": (
                f"🚨 CRITICAL: {anomaly_count} anomalies detected! Immediate investigation required."
                if anomaly_count > 10 else
                f"⚠️  WARNING: {anomaly_count} anomalies detected. Monitor closely."
                if anomaly_count > 3 else
                f"✅ System behavior is normal. {anomaly_count} minor anomalies detected."
            )
        }
        
        logger.info(f"✅ Anomaly detection complete: {anomaly_count} anomalies found")
        
        return json.dumps(analysis, indent=2)
        
    except Exception as e:
        error_msg = f"❌ Error detecting anomalies: {str(e)}"
        logger.error(error_msg)
        import traceback
        logger.error(traceback.format_exc())
        return error_msg


if __name__ == "__main__":
    logger.info("=" * 80)
    logger.info("🚀 Starting Custom Agent MCP Server")
    logger.info("=" * 80)
    logger.info(f"📍 Intersight URL: {INTERSIGHT_BASE_URL}")
    logger.info(f"📍 ACI URL: {ACI_BASE_URL}")
    logger.info(f"📍 RAG Server URL: {RAG_SERVER_URL}")
    logger.info("-" * 80)
    
    # Check for command line arguments
    transport = MCP_TRANSPORT
    if "--http" in sys.argv or "--sse" in sys.argv:
        transport = "http"
    elif "--stdio" in sys.argv:
        transport = "stdio"
    
    # Start server based on transport type
    if transport.lower() in ["http", "sse"]:
        logger.info("🌐 Transport Mode: HTTP (SSE)")
        logger.info(f"🔗 Server will be available at: http://{MCP_HTTP_HOST}:{MCP_HTTP_PORT}")
        logger.info(f"📝 API endpoints:")
        logger.info(f"   • POST http://{MCP_HTTP_HOST}:{MCP_HTTP_PORT}/sse")
        logger.info(f"   • Health: GET http://{MCP_HTTP_HOST}:{MCP_HTTP_PORT}/health")
        logger.info("-" * 80)
        logger.info("✅ Starting server in HTTP mode...")
        logger.info("")
        
        # Run with SSE transport (HTTP)
        mcp.run(transport="sse", host=MCP_HTTP_HOST, port=MCP_HTTP_PORT)
    else:
        logger.info("📟 Transport Mode: STDIO")
        logger.info("ℹ️  Server will communicate via standard input/output")
        logger.info("ℹ️  To use HTTP mode, set MCP_TRANSPORT=http or use --http flag")
        logger.info("-" * 80)
        logger.info("✅ Starting server in STDIO mode...")
        logger.info("")
        
        # Run with STDIO transport (default)
        mcp.run(transport="stdio")


