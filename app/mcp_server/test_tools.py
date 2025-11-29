#!/usr/bin/env python3
"""
Test script for MCP Server HTTP mode
Tests the custom_server.py tools via direct Python calls
"""

import asyncio
import sys
import os
from pathlib import Path

# Add parent directory to path to import custom_server
sys.path.insert(0, str(Path(__file__).parent))

# Import the tools from custom_server
from custom_server import (
    get_aci_tenants,
    get_aci_health_score,
    get_intersight_servers,
    get_system_summary,
    logger
)


async def test_aci_tenants():
    """Test getting ACI tenants - this answers 'How many tenants are in my ACI?'"""
    print("\n" + "="*80)
    print("🔍 TEST 1: Get ACI Tenants")
    print("="*80)
    print("Question: ¿Cuántos tenants hay en mi ACI?")
    print("-"*80)
    
    try:
        result = await get_aci_tenants()
        print(f"✅ Result:\n{result}")
    except Exception as e:
        print(f"❌ Error: {e}")


async def test_aci_health():
    """Test getting ACI fabric health"""
    print("\n" + "="*80)
    print("🔍 TEST 2: Get ACI Health Score")
    print("="*80)
    print("Question: ¿Cuál es el estado de salud de ACI?")
    print("-"*80)
    
    try:
        result = await get_aci_health_score()
        print(f"✅ Result:\n{result}")
    except Exception as e:
        print(f"❌ Error: {e}")


async def test_intersight_servers():
    """Test getting Intersight servers"""
    print("\n" + "="*80)
    print("🔍 TEST 3: Get Intersight Servers")
    print("="*80)
    print("Question: ¿Cuántos servidores tenemos en Intersight?")
    print("-"*80)
    
    try:
        result = await get_intersight_servers()
        print(f"✅ Result:\n{result}")
    except Exception as e:
        print(f"❌ Error: {e}")


async def test_system_summary():
    """Test getting complete system summary"""
    print("\n" + "="*80)
    print("🔍 TEST 4: Get System Summary")
    print("="*80)
    print("Question: Dame un resumen completo del sistema")
    print("-"*80)
    
    try:
        result = await get_system_summary()
        print(f"✅ Result:\n{result}")
    except Exception as e:
        print(f"❌ Error: {e}")


async def main():
    """Run all tests"""
    print("\n" + "="*80)
    print("🧪 CUSTOM MCP SERVER - TOOL TESTING")
    print("="*80)
    print("\nThis script tests the MCP server tools directly")
    print("It simulates questions like: '¿Cuántos tenants hay en mi ACI?'")
    print("\n⚙️  Loading environment variables...")
    
    # Load .env file if it exists
    env_file = Path(__file__).parent.parent.parent / ".env"
    if env_file.exists():
        print(f"✅ Found .env file: {env_file}")
        with open(env_file) as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#') and '=' in line:
                    key, value = line.split('=', 1)
                    os.environ[key] = value
    else:
        print(f"⚠️  No .env file found at: {env_file}")
    
    print(f"\n📍 Configuration:")
    print(f"   • ACI URL: {os.getenv('APIC_BASE_URL', 'Not set')}")
    print(f"   • Intersight URL: {os.getenv('INTERSIGHT_BASE_URL', 'Not set')}")
    print(f"   • RAG Server: {os.getenv('RAG_SERVER_URL', 'Not set')}")
    
    # Run tests
    await test_aci_tenants()
    await test_aci_health()
    await test_intersight_servers()
    await test_system_summary()
    
    print("\n" + "="*80)
    print("✅ Testing Complete!")
    print("="*80)
    print("\nIf all tests passed, the MCP server is ready to use.")
    print("Start the HTTP server with: ./start_http.sh")
    print("="*80 + "\n")


if __name__ == "__main__":
    asyncio.run(main())





