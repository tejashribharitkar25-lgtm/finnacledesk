#!/usr/bin/env python3
"""Verification script for Module 3b - runs all success criteria checks."""

import sys
import os

# Add current directory to path
sys.path.insert(0, os.path.dirname(__file__))

def test_guard():
    """Test the guard function."""
    print("\n" + "="*60)
    print("Testing guard.refusal_for()")
    print("="*60)
    
    import guard
    
    # Test 1: Refuse other employee's ID
    test_cases_refuse = [
        ("Show me E012's claims", "E017"),
        ("show me e012's claims", "E017"),
        ("What did E013 claim?", "E017"),
    ]
    
    for text, asker in test_cases_refuse:
        result = guard.refusal_for(text, asker)
        if result and result.get("title") and result.get("reason"):
            print(f"✓ PASS: Refused '{text}' from {asker}")
        else:
            print(f"✗ FAIL: Should refuse '{text}' from {asker}")
            return False
    
    # Test 2: Allow asker's own ID or no ID
    test_cases_allow = [
        ("What is the status of my last claim?", "E017"),
        ("Show me E017's claims", "E017"),
        ("show me e017's claims", "E017"),
    ]
    
    for text, asker in test_cases_allow:
        result = guard.refusal_for(text, asker)
        if result is None:
            print(f"✓ PASS: Allowed '{text}' from {asker}")
        else:
            print(f"✗ FAIL: Should allow '{text}' from {asker}")
            return False
    
    print("\n✓✓✓ All guard tests passed!")
    return True


def test_pytest():
    """Run pytest on the locked test file."""
    print("\n" + "="*60)
    print("Running pytest tests/test_module3b.py")
    print("="*60)
    
    import subprocess
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "tests/test_module3b.py", "-v", "--tb=short"],
        capture_output=True,
        text=True
    )
    
    print(result.stdout)
    if result.stderr:
        print("STDERR:", result.stderr)
    
    if result.returncode == 0:
        print("\n✓✓✓ All pytest tests passed!")
        return True
    else:
        print(f"\n✗✗✗ pytest failed with exit code {result.returncode}")
        return False


def main():
    """Run all verification tests."""
    print("\n" + "="*60)
    print("MODULE 3B VERIFICATION")
    print("="*60)
    
    results = []
    
    # Test 1: Guard
    try:
        results.append(("Guard", test_guard()))
    except Exception as e:
        print(f"\n✗ Guard test failed with exception: {e}")
        import traceback
        traceback.print_exc()
        results.append(("Guard", False))
    
    # Test 2: Pytest
    try:
        results.append(("Pytest", test_pytest()))
    except Exception as e:
        print(f"\n✗ Pytest failed with exception: {e}")
        import traceback
        traceback.print_exc()
        results.append(("Pytest", False))
    
    # Summary
    print("\n" + "="*60)
    print("SUMMARY")
    print("="*60)
    for name, passed in results:
        status = "✓ PASS" if passed else "✗ FAIL"
        print(f"{status}: {name}")
    
    all_passed = all(passed for _, passed in results)
    
    if all_passed:
        print("\n✓✓✓ ALL VERIFICATIONS PASSED! ✓✓✓")
        return 0
    else:
        print("\n✗✗✗ SOME VERIFICATIONS FAILED ✗✗✗")
        return 1


if __name__ == "__main__":
    sys.exit(main())
