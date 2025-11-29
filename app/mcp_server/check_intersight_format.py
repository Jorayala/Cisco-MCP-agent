#!/usr/bin/env python3
"""
Check Intersight Credentials Format (No external dependencies)
Only validates format, doesn't test authentication
"""

import os
from pathlib import Path

# Load .env manually (no python-dotenv needed)
# .env is in Custom-Agent-Grupo40/.env (two levels up from mcp_server/)
env_path = Path(__file__).parent.parent.parent / ".env"

print("=" * 80)
print("🔐 Intersight Credentials Format Checker")
print("=" * 80)
print()

# Parse .env file manually
env_vars = {}
if env_path.exists():
    print(f"✓ Found .env file: {env_path}")
    with open(env_path, 'r') as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith('#') and '=' in line:
                key, value = line.split('=', 1)
                env_vars[key.strip()] = value.strip()
else:
    print(f"❌ .env file not found: {env_path}")
    exit(1)

print()
print("📋 Configuration Check:")
print("-" * 80)

# Get credentials
api_key_id = env_vars.get("INTERSIGHT_API_KEY", "")
api_secret = env_vars.get("INTERSIGHT_SECRET_KEY", "")
api_secret_file = env_vars.get("INTERSIGHT_API_SECRET_FILE", "")
base_url = env_vars.get("INTERSIGHT_BASE_URL", "https://intersight.com")

# Display configuration
print(f"✓ Base URL: {base_url}")

if api_key_id:
    if len(api_key_id) > 30:
        print(f"✓ API Key ID: {api_key_id[:20]}...{api_key_id[-10:]}")
    else:
        print(f"✓ API Key ID: {api_key_id}")
    
    # Check if it has the / separator
    if '/' not in api_key_id:
        print("  ⚠️  WARNING: API Key should contain '/' separator")
        print("     Format should be: xxxxx/yyyyy")
else:
    print(f"✗ API Key ID: NOT SET ❌")

print(f"✓ API Secret (inline): {'SET (' + str(len(api_secret)) + ' chars)' if api_secret else 'NOT SET'}")
print(f"✓ API Secret File: {api_secret_file if api_secret_file else 'NOT SET'}")
print()

# Validate configuration
errors = []
warnings = []

if not api_key_id:
    errors.append("INTERSIGHT_API_KEY not set in .env")

if not api_secret and not api_secret_file:
    errors.append("Neither INTERSIGHT_SECRET_KEY nor INTERSIGHT_API_SECRET_FILE set in .env")

if errors:
    print("❌ CONFIGURATION ERRORS:")
    for error in errors:
        print(f"   • {error}")
    print()
    print("💡 Add these to your .env:")
    print("   INTERSIGHT_API_KEY=5983e7b43e95200001be21cf62684bec7564612305027750c/f659ee80e75646813001ee86e7")
    print("   INTERSIGHT_API_SECRET_FILE=/ruta/completa/a/SecretKey.txt")
    print()
    exit(1)

# Get secret key content
secret_key_content = None
secret_key_source = None

if api_secret:
    # Handle escaped newlines
    secret_key_content = api_secret.replace('\\n', '\n')
    secret_key_source = "inline (INTERSIGHT_SECRET_KEY)"
elif api_secret_file:
    secret_file_path = Path(api_secret_file)
    if not secret_file_path.exists():
        print(f"❌ ERROR: Secret file not found: {api_secret_file}")
        print(f"   Absolute path: {secret_file_path.absolute()}")
        print()
        exit(1)
    with open(secret_file_path, 'r') as f:
        secret_key_content = f.read()
    secret_key_source = f"file ({api_secret_file})"

print(f"✓ Using API secret from: {secret_key_source}")
print()

# Analyze secret key format
print("🔍 Secret Key Format Analysis:")
print("-" * 80)
print(f"Total length: {len(secret_key_content)} characters")
print(f"First 60 chars: {secret_key_content[:60]}...")
print()

# Check markers
has_begin = '-----BEGIN RSA PRIVATE KEY-----' in secret_key_content
has_end = '-----END RSA PRIVATE KEY-----' in secret_key_content

print(f"{'✓' if has_begin else '✗'} Contains BEGIN marker: {'YES' if has_begin else 'NO ❌'}")
print(f"{'✓' if has_end else '✗'} Contains END marker: {'YES' if has_end else 'NO ❌'}")

# Count newlines
newline_count = secret_key_content.count('\n')
print(f"{'✓' if newline_count >= 5 else '✗'} Number of newlines: {newline_count} {'(OK)' if newline_count >= 5 else '(Too few ❌)'}")

# Check for literal \n
has_literal_backslash_n = '\\n' in secret_key_content
literal_n_check = '✓' if not has_literal_backslash_n else '✗'
literal_n_result = 'YES' if not has_literal_backslash_n else 'NO (contains \\n) ❌'
print(f"{literal_n_check} No literal \\n: {literal_n_result}")

print()

# Detect issues
issues = []
suggestions = []

if not has_begin:
    issues.append("Missing '-----BEGIN RSA PRIVATE KEY-----' marker")
    suggestions.append("Verify the secret key file/content is complete")

if not has_end:
    issues.append("Missing '-----END RSA PRIVATE KEY-----' marker")
    suggestions.append("Verify the secret key file/content is complete")

if newline_count < 5:
    issues.append("Too few newlines (key might be on one line)")
    suggestions.append("If using inline secret, ensure \\n are present between lines")
    suggestions.append("BETTER: Use INTERSIGHT_API_SECRET_FILE with a real file")

if has_literal_backslash_n:
    issues.append("Contains literal '\\n' instead of actual newlines")
    suggestions.append("If using a file, check that it has real newlines, not \\n text")

# Check if key looks base64-ish (should have content between markers)
if has_begin and has_end:
    # Extract content between markers
    begin_idx = secret_key_content.find('-----BEGIN RSA PRIVATE KEY-----')
    end_idx = secret_key_content.find('-----END RSA PRIVATE KEY-----')
    if begin_idx >= 0 and end_idx > begin_idx:
        key_content = secret_key_content[begin_idx + len('-----BEGIN RSA PRIVATE KEY-----'):end_idx]
        key_content_clean = key_content.replace('\n', '').replace('\r', '').replace(' ', '')
        
        print(f"Key content length (without markers): {len(key_content_clean)} chars")
        
        if len(key_content_clean) < 100:
            issues.append("Key content seems too short")
            suggestions.append("Verify the complete key was copied")
        else:
            print("✓ Key content length looks reasonable")

print()

if issues:
    print("⚠️  ISSUES DETECTED:")
    for issue in issues:
        print(f"   • {issue}")
    print()
    
    if suggestions:
        print("💡 SUGGESTIONS:")
        for suggestion in suggestions:
            print(f"   • {suggestion}")
    
    print()
    print("📝 CORRECT FORMAT EXAMPLE:")
    print("-" * 80)
    print("The secret key should look like this:")
    print()
    print("-----BEGIN RSA PRIVATE KEY-----")
    print("MIIEpAIBAAKCAQEA...")
    print("(multiple lines of base64)")
    print("...+1234567890abcdef==")
    print("-----END RSA PRIVATE KEY-----")
    print()
    
    print("❌ Test Result: POTENTIAL FORMAT ISSUES DETECTED")
    print("   The secret key format needs to be fixed before testing authentication")
    print()
    exit(1)
else:
    print("✅ Secret Key Format Looks Correct!")
    print()
    print("📊 Summary:")
    print(f"   • API Key ID: Configured ✓")
    print(f"   • Secret Key: Configured from {secret_key_source} ✓")
    print(f"   • Format: Valid PEM format ✓")
    print()
    print("🎯 Next Steps:")
    print("   1. Test authentication from Docker:")
    print("      cd Custom-Agent-Grupo40")
    print("      docker-compose restart custom-agent-backend")
    print()
    print("   2. From the frontend, ask:")
    print("      '¿Cuántos servidores hay en mi Intersight?'")
    print()
    print("   3. Check logs:")
    print("      docker logs -f custom-agent-backend")
    print()
    print("✅ Configuration appears valid! Ready to test authentication.")
    print()
    exit(0)

