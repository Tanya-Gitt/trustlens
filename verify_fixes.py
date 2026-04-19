#!/usr/bin/env python3
import urllib.request
import json

print("=" * 70)
print("ENGINEERING HYGIENE FIXES - VERIFICATION")
print("=" * 70)

# FIX 1: Confidence should be "LOW" not "NONE"
print("\n✅ FIX 1: Confidence enum (NONE → LOW)")
try:
    response = urllib.request.urlopen('http://localhost:9000/analyze/unknown.com', timeout=5)
    data = json.loads(response.read())
    confidence = data.get('confidence')
    print(f"   Confidence: '{confidence}'")
    if confidence == "LOW":
        print("   ✅ PASS")
    else:
        print(f"   ❌ FAIL - still '{confidence}'")
except Exception as e:
    print(f"   ❌ Error: {e}")

# FIX 3: Port configuration
print("\n✅ FIX 3: Port configuration (ENV variable)")
with open('/Users/krishna/trustlens/backend/server.py', 'r') as f:
    if 'os.environ.get("PORT"' in f.read():
        print("   ✅ PASS - PORT env var added")
    else:
        print("   ❌ FAIL - hardcoded still")

print("\n" + "=" * 70)
print("Done")
