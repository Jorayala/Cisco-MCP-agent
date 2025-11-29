#!/usr/bin/env python3
"""
Test Intersight Authentication
Tests if Intersight credentials are correctly configured
"""

import os
import sys
import asyncio
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent / "mcp_server_external"))

from dotenv import load_dotenv
from intersight_auth_manager import IntersightAuthManager

# Load environment variables
env_path = Path(__file__).parent.parent / ".env"
load_dotenv(env_path)

print("=" * 80)
print("🔐 Intersight Authentication Test")
print("=" * 80)
print()

# Get credentials from environment
api_key_id = os.getenv("INTERSIGHT_API_KEY")
api_secret = os.getenv("INTERSIGHT_SECRET_KEY")  # Note: uses INTERSIGHT_SECRET_KEY
api_secret_file = os.getenv("INTERSIGHT_API_SECRET_FILE")
base_url = os.getenv("INTERSIGHT_BASE_URL", "https://intersight.com")

print("📋 Configuration Check:")
print("-" * 80)
print(f"✓ Base URL: {base_url}")
if api_key_id:
    if len(api_key_id) > 30:
        print(f"✓ API Key ID: {api_key_id[:20]}...{api_key_id[-10:]}")
    else:
        print(f"✓ API Key ID: {api_key_id}")
else:
    print(f"✗ API Key ID: NOT SET ❌")
    
print(f"✓ API Secret (inline): {'SET (' + str(len(api_secret)) + ' chars)' if api_secret else 'NOT SET'}")
print(f"✓ API Secret File: {api_secret_file if api_secret_file else 'NOT SET'}")
print()

# Validate configuration
if not api_key_id:
    print("❌ ERROR: INTERSIGHT_API_KEY not set in .env")
    print()
    print("💡 Add this to your .env:")
    print("   INTERSIGHT_API_KEY=your-api-key-id/goes-here")
    print()
    sys.exit(1)

if not api_secret and not api_secret_file:
    print("❌ ERROR: Neither INTERSIGHT_SECRET_KEY nor INTERSIGHT_API_SECRET_FILE set in .env")
    print()
    print("💡 Add one of these to your .env:")
    print("   Option A: INTERSIGHT_API_SECRET_FILE=/path/to/SecretKey.txt")
    print("   Option B: INTERSIGHT_SECRET_KEY=-----BEGIN RSA PRIVATE KEY-----\\n...")
    print()
    sys.exit(1)

# Get secret key content
secret_key_content = None
if api_secret:
    # Handle escaped newlines
    secret_key_content = api_secret.replace('\\n', '\n')
    print("✓ Using inline API secret from INTERSIGHT_SECRET_KEY")
elif api_secret_file:
    secret_file_path = Path(api_secret_file)
    if not secret_file_path.exists():
        print(f"❌ ERROR: Secret file not found: {api_secret_file}")
        print(f"   Looked in: {secret_file_path.absolute()}")
        print()
        sys.exit(1)
    with open(secret_file_path, 'r') as f:
        secret_key_content = f.read()
    print(f"✓ Using API secret from file: {api_secret_file}")

print()
print("🔍 Secret Key Format Check:")
print("-" * 80)
print(f"Secret key length: {len(secret_key_content)} characters")
print(f"First 50 chars: {secret_key_content[:50]}...")
print(f"Contains BEGIN: {'YES ✓' if '-----BEGIN' in secret_key_content else 'NO ❌'}")
print(f"Contains END: {'YES ✓' if '-----END' in secret_key_content else 'NO ❌'}")
print(f"Contains RSA PRIVATE KEY: {'YES ✓' if 'RSA PRIVATE KEY' in secret_key_content else 'NO ❌'}")

# Count newlines
newline_count = secret_key_content.count('\n')
print(f"Number of newlines: {newline_count}")

# Check for common issues
issues = []
if '-----BEGIN RSA PRIVATE KEY-----' not in secret_key_content:
    issues.append("Missing BEGIN marker")
if '-----END RSA PRIVATE KEY-----' not in secret_key_content:
    issues.append("Missing END marker")
if newline_count < 5:
    issues.append("Too few newlines (key might be on one line)")
if '\\n' in secret_key_content:
    issues.append("Contains literal \\n instead of actual newlines")

if issues:
    print()
    print("⚠️  POTENTIAL ISSUES DETECTED:")
    for issue in issues:
        print(f"   • {issue}")
    print()
    print("💡 The key should look like:")
    print("   -----BEGIN RSA PRIVATE KEY-----")
    print("   MIIEpAIBAAKCAQEA...")
    print("   (multiple lines)")
    print("   -----END RSA PRIVATE KEY-----")
else:
    print()
    print("✅ Secret key format looks correct!")
print()

# Test authentication
print("🧪 Testing Authentication:")
print("-" * 80)

async def test_auth():
    try:
        # Create auth manager
        auth_manager = IntersightAuthManager()
        print("✓ IntersightAuthManager created")
        
        # Initialize
        await auth_manager.initialize()
        
        if not auth_manager._initialized:
            print("❌ Failed to initialize auth manager")
            print("   Check the error messages above")
            return False
        
        print("✓ Auth manager initialized successfully")
        
        # Test API call
        endpoint = "/api/v1/compute/PhysicalSummaries"
        print(f"✓ Testing API call to: {base_url}{endpoint}")
        print()
        
        result = await auth_manager.make_request("GET", endpoint)
        
        print("✅ SUCCESS! Authentication is working correctly!")
        print()
        
        if 'Results' in result:
            print(f"✅ Found {len(result['Results'])} servers in Intersight")
            print()
            # Show first server as example
            if result['Results']:
                server = result['Results'][0]
                print("Example server:")
                print(f"   • Model: {server.get('Model', 'N/A')}")
                print(f"   • Serial: {server.get('Serial', 'N/A')}")
                print(f"   • Name: {server.get('Name', 'N/A')}")
        
        print()
        print("🎉 Your Intersight credentials are configured correctly!")
        print()
        return True
        
    except RuntimeError as e:
        error_msg = str(e)
        print("❌ AUTHENTICATION FAILED")
        print()
        print(f"Error: {error_msg}")
        print()
        
        if "401" in error_msg or "Unauthorized" in error_msg:
            print("💡 Possible causes:")
            print("   1. API Key ID is incorrect")
            print("   2. Secret key doesn't match the API Key")
            print("   3. Secret key format is incorrect (check above)")
            print("   4. The API key has been revoked or expired in Intersight")
            print()
            print("🔧 Solutions:")
            print("   • Verify the API Key ID in Intersight matches exactly")
            print("   • Ensure the SecretKey.txt file corresponds to this API Key")
            print("   • Try regenerating the API Key in Intersight")
        elif "Network" in error_msg or "Connection" in error_msg:
            print("💡 This appears to be a network connectivity issue")
            print("   • Check if you can reach intersight.com")
            print("   • Verify VPN or firewall settings")
        
        print()
        return False
        
    except Exception as e:
        print(f"❌ UNEXPECTED ERROR:")
        print(f"   {type(e).__name__}: {str(e)}")
        print()
        
        import traceback
        print("Full traceback:")
        traceback.print_exc()
        print()
        return False

# Run async test
success = asyncio.run(test_auth())

print("=" * 80)
if success:
    print("✅ Test completed successfully!")
    print("=" * 80)
    sys.exit(0)
else:
    print("❌ Test failed - see errors above")
    print("=" * 80)
    sys.exit(1)

