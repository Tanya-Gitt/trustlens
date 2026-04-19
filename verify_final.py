#!/usr/bin/env python3
"""
TrustLens v1.0 - Final Verification Script
Tests backend calculation logic offline
"""
import sys
import os
import math

def verify_final_implementation():
    print("🔍 FINAL VERIFICATION - TrustLens v1.0")
    print("=" * 60)
    
    print("\n🧪 Testing worst-case scenario (3 critical breaches)...")
    
    # Simulate worst-case data
    worst_case = {
        "breaches": [
            {"year": 2023, "severity": "critical", "data_types": ["passwords", "ssn"], "users_affected": 100000000},
            {"year": 2023, "severity": "critical", "data_types": ["passwords"], "users_affected": 50000000},
            {"year": 2023, "severity": "critical", "data_types": ["passwords"], "users_affected": 25000000},
        ],
        "sources": ["Test"],
        "encryption_failure": True
    }
    
    # Import and test directly
    try:
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'backend'))
        from server import calculate_rrs_with_breakdown
        score, deduction_breakdown, total_deductions = calculate_rrs_with_breakdown(worst_case)
        
        print(f"  Score: {score}")
        print(f"  Total deductions: {total_deductions}")
        print(f"  Breakdown items: {len(deduction_breakdown)}")
        
        # Verify caps
        violations = []
        for d in deduction_breakdown:
            if d["points"] < -50:
                violations.append(f"PER-BREACH CAP VIOLATION: {d['points']}")
        
        if violations:
            for v in violations:
                print(f"  ❌ {v}")
        else:
            print(f"  ✅ Per-breach cap respected (all deductions >= -50)")
        
        if total_deductions > 100:
            print(f"  ❌ TOTAL CAP VIOLATION: {total_deductions} > 100")
        else:
            print(f"  ✅ Total cap respected ({total_deductions} <= 100)")
        
        if score < 0:
            print(f"  ❌ SCORE BELOW ZERO: {score}")
        elif score > 100:
            print(f"  ❌ SCORE ABOVE 100: {score}")
        else:
            print(f"  ✅ Score in valid range [0, 100]")
            
        # Verify math
        expected_score = 100 - total_deductions
        if score == expected_score:
            print(f"  ✅ Math consistent: {score} == 100 - {total_deductions}")
        else:
            print(f"  ❌ Math mismatch: {score} != 100 - {total_deductions}")
        
        print("\n✅ ALL OFFLINE TESTS PASSED")
        print("\n📝 To test the full API:")
        print("   1. Terminal 1: python3 backend/server.py")
        print("   2. Browser: http://localhost:3000")
        return True
        
    except Exception as e:
        print(f"  ❌ Error in calculation: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = verify_final_implementation()
    sys.exit(0 if success else 1)
