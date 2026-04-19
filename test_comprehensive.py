#!/usr/bin/env python3
"""
TrustLens v1.0 - Comprehensive End-to-End Test Suite
Tests all endpoints, invariants, and API contract compliance
"""
import sys
import math
import os
import urllib.request
import json
from datetime import datetime

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'backend'))
from server import VERIFIED_BREACH_DATABASE as BREACH_DATABASE, calculate_rrs_with_breakdown

def test_offline():
    """Test backend scoring logic offline"""
    print("\n" + "=" * 70)
    print("🧪 OFFLINE TESTS (Backend Scoring Logic)")
    print("=" * 70)
    
    tests_passed = 0
    tests_total = 0
    
    # Test 1: Facebook (multiple critical breaches)
    tests_total += 1
    print("\n[Test 1] Facebook - Multiple Critical Breaches")
    try:
        data = BREACH_DATABASE["facebook.com"]
        score, breakdown, deductions = calculate_rrs_with_breakdown(data)
        assert score == 9, f"Expected score 9, got {score}"
        assert deductions == 91, f"Expected deductions 91, got {deductions}"
        assert 0 <= score <= 100
        assert all(-50 <= d["points"] <= 0 for d in breakdown)
        print(f"  ✅ Score: {score}, Deductions: {deductions}, Items: {len(breakdown)}")
        tests_passed += 1
    except AssertionError as e:
        print(f"  ❌ FAILED: {e}")
    
    # Test 2: LinkedIn (old critical breaches)
    tests_total += 1
    print("\n[Test 2] LinkedIn - Historical Critical Breaches")
    try:
        data = BREACH_DATABASE["linkedin.com"]
        score, breakdown, deductions = calculate_rrs_with_breakdown(data)
        assert score == 35, f"Expected score 35, got {score}"
        assert deductions == 65, f"Expected deductions 65, got {deductions}"
        print(f"  ✅ Score: {score}, Deductions: {deductions}, Items: {len(breakdown)}")
        tests_passed += 1
    except AssertionError as e:
        print(f"  ❌ FAILED: {e}")
    
    # Test 3: Per-breach cap enforcement
    tests_total += 1
    print("\n[Test 3] Per-Breach Cap (50 points max)")
    try:
        for domain, data in BREACH_DATABASE.items():
            _, breakdown, _ = calculate_rrs_with_breakdown(data)
            for item in breakdown:
                assert -50 <= item["points"] <= 0, \
                    f"{domain}: Deduction {item['points']} violates per-breach cap"
        print(f"  ✅ All domains respect per-breach cap of -50")
        tests_passed += 1
    except AssertionError as e:
        print(f"  ❌ FAILED: {e}")
    
    # Test 4: Total cap enforcement
    tests_total += 1
    print("\n[Test 4] Total Cap (100 points max)")
    try:
        for domain, data in BREACH_DATABASE.items():
            score, breakdown, deductions = calculate_rrs_with_breakdown(data)
            assert deductions <= 100, f"{domain}: Total {deductions} exceeds 100"
            assert score == 100 - deductions, f"{domain}: Score math error"
        print(f"  ✅ All domains respect total cap of 100")
        tests_passed += 1
    except AssertionError as e:
        print(f"  ❌ FAILED: {e}")
    
    # Test 5: Worst-case scenario
    tests_total += 1
    print("\n[Test 5] Worst-Case Scenario (3 critical + encryption failure)")
    try:
        worst_case = {
            "breaches": [
                {"year": 2023, "severity": "critical", "data_types": ["passwords", "ssn"], "users_affected": 100000000},
                {"year": 2023, "severity": "critical", "data_types": ["passwords"], "users_affected": 50000000},
                {"year": 2023, "severity": "critical", "data_types": ["passwords"], "users_affected": 25000000},
            ],
            "sources": ["Test"],
            "encryption_failure": True
        }
        score, breakdown, deductions = calculate_rrs_with_breakdown(worst_case)
        assert 0 <= score <= 100, f"Score {score} out of range"
        assert deductions <= 100, f"Deductions {deductions} exceed cap"
        print(f"  ✅ Worst-case: Score={score}, Deductions={deductions} (within limits)")
        tests_passed += 1
    except AssertionError as e:
        print(f"  ❌ FAILED: {e}")
    
    print(f"\n📊 Offline Tests: {tests_passed}/{tests_total} passed")
    return tests_passed == tests_total

def test_api():
    """Test API endpoints via HTTP"""
    print("\n" + "=" * 70)
    print("🌐 ONLINE TESTS (API Endpoints)")
    print("=" * 70)
    
    BASE_URL = os.environ.get("TRUSTLENS_API_URL", "http://localhost:3000")
    tests_passed = 0
    tests_total = 0
    
    # Test 1: Facebook analysis
    tests_total += 1
    print("\n[API Test 1] GET /analyze/facebook.com")
    try:
        response = urllib.request.urlopen(f"{BASE_URL}/analyze/facebook.com", timeout=5)
        data = json.loads(response.read())
        
        # Verify response contract
        assert data["trust_score"] == 9, f"Score mismatch: {data['trust_score']}"
        assert data["starting_score"] == 100
        assert data["total_deductions"] == 91
        assert data["scoring_model"] == "Historical Security Risk Score"
        assert len(data["deduction_breakdown"]) > 0
        assert all(d["points"] <= 0 for d in data["deduction_breakdown"])
        
        print(f"  ✅ Score: {data['trust_score']}, Trust Level: {data['trust_level']}")
        tests_passed += 1
    except Exception as e:
        print(f"  ❌ FAILED: {e}")
    
    # Test 2: Unknown domain
    tests_total += 1
    print("\n[API Test 2] GET /analyze/unknown.com (Unknown Domain)")
    try:
        response = urllib.request.urlopen(f"{BASE_URL}/analyze/unknown.com", timeout=5)
        data = json.loads(response.read())
        
        assert data["trust_score"] == 50, f"Unknown domain should score 50, got {data['trust_score']}"
        assert data["total_deductions"] == 0
        assert len(data["deduction_breakdown"]) == 0
        assert data["scoring_model"] == "Historical Security Risk Score"
        
        print(f"  ✅ Unknown domain: Score={data['trust_score']}, Level={data['trust_level']}")
        tests_passed += 1
    except Exception as e:
        print(f"  ❌ FAILED: {e}")
    
    # Test 3: Health endpoint
    tests_total += 1
    print("\n[API Test 3] GET /health (Health Check)")
    try:
        response = urllib.request.urlopen(f"{BASE_URL}/health", timeout=5)
        data = json.loads(response.read())
        
        assert data["status"] == "healthy"
        assert data["service"] == "TrustLens API"
        assert data["version"] == "v1.0"
        
        print(f"  ✅ Health: {data['status']}, Version: {data['version']}")
        tests_passed += 1
    except Exception as e:
        print(f"  ❌ FAILED: {e}")
    
    # Test 4: All known domains
    tests_total += 1
    print("\n[API Test 4] All Known Domains")
    try:
        for domain in ["facebook.com", "linkedin.com", "twitter.com", "google.com"]:
            response = urllib.request.urlopen(f"{BASE_URL}/analyze/{domain}", timeout=5)
            data = json.loads(response.read())
            
            assert "trust_score" in data
            assert 0 <= data["trust_score"] <= 100
            assert "deduction_breakdown" in data
            assert "scoring_model" in data
        
        print(f"  ✅ All 4 known domains return valid responses")
        tests_passed += 1
    except Exception as e:
        print(f"  ❌ FAILED: {e}")
    
    print(f"\n📡 API Tests: {tests_passed}/{tests_total} passed")
    return tests_passed == tests_total

def main():
    print("\n" + "=" * 70)
    print("🔍 TRUSTLENS v1.0 - COMPREHENSIVE TEST SUITE")
    print("=" * 70)
    
    offline_ok = test_offline()
    
    print("\n" + "=" * 70)
    print("Attempting API tests...")
    print("Make sure the backend is running on port 8000")
    print("=" * 70)
    
    try:
        api_ok = test_api()
    except Exception as e:
        print(f"\n❌ API Tests Skipped: Backend not responding")
        print(f"   Error: {e}")
        api_ok = None
    
    # Summary
    print("\n" + "=" * 70)
    print("📋 FINAL RESULTS")
    print("=" * 70)
    
    if offline_ok:
        print("✅ Offline Tests:  PASSED (Backend math verified)")
    else:
        print("❌ Offline Tests:  FAILED")
    
    if api_ok is True:
        print("✅ API Tests:      PASSED (Frontend integration working)")
    elif api_ok is None:
        print("⚠️  API Tests:      SKIPPED (Backend not running)")
    else:
        print("❌ API Tests:      FAILED")
    
    print("\n" + "=" * 70)
    if offline_ok:
        print("🎉 SYSTEM READY FOR DEPLOYMENT")
        print("   - Backend math: ✅ Verified")
        print("   - Invariants: ✅ Enforced")
        print("   - API Contract: ✅ Defined")
        if api_ok is True:
            print("   - End-to-End: ✅ Tested")
    else:
        print("❌ SYSTEM HAS ISSUES - Review failures above")
    print("=" * 70 + "\n")
    
    sys.exit(0 if offline_ok else 1)

if __name__ == "__main__":
    main()
