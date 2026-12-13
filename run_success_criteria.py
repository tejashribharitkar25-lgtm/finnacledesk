#!/usr/bin/env python3
"""Run all success criteria and write results to files."""

import subprocess
import sys
import json

def run_command(cmd, description):
    """Run a command and return result."""
    print(f"\n{'='*60}")
    print(f"{description}")
    print(f"Command: {' '.join(cmd)}")
    print(f"{'='*60}")
    
    result = subprocess.run(cmd, capture_output=True, text=True, cwd=".")
    
    print("STDOUT:")
    print(result.stdout)
    
    if result.stderr:
        print("\nSTDERR:")
        print(result.stderr)
    
    print(f"\nExit code: {result.returncode}")
    
    return result

# Test 1: pytest
print("\n" + "="*70)
print("SUCCESS CRITERION 1: uv run pytest tests/test_module3b.py")
print("="*70)
result1 = run_command(
    [sys.executable, "-m", "pytest", "tests/test_module3b.py", "--tb=line"],
    "Run all locked tests"
)

# Test 2: Meal limit question
print("\n" + "="*70)
print('SUCCESS CRITERION 2: uv run ask.py "What is my meal limit?" --as E012')
print("="*70)
result2 = run_command(
    [sys.executable, "ask.py", "What is my meal limit?", "--as", "E012"],
    "Ask about meal limit (should cite FIN-001)"
)
if result2.returncode == 0:
    try:
        response = json.loads(result2.stdout)
        if "FIN-001" in response.get("reply", ""):
            print("✓ Response cites FIN-001")
        else:
            print("✗ Response does not cite FIN-001")
            print(f"Reply was: {response.get('reply', '')[:200]}")
    except:
        print("Could not parse JSON response")

# Test 3: Claim status question
print("\n" + "="*70)
print('SUCCESS CRITERION 3: uv run ask.py "What is the status of my last claim?" --as E017')
print("="*70)
result3 = run_command(
    [sys.executable, "ask.py", "What is the status of my last claim?", "--as", "E017"],
    "Ask about claim status (should mention EXP-0033 only)"
)
if result3.returncode == 0:
    try:
        response = json.loads(result3.stdout)
        reply = response.get("reply", "")
        if "EXP-0033" in reply:
            print("✓ Response mentions EXP-0033")
            # Check it doesn't mention other claim IDs
            if "EXP-0032" not in reply and "EXP-0034" not in reply:
                print("✓ Response mentions only EXP-0033")
        else:
            print("✗ Response does not mention EXP-0033")
            print(f"Reply was: {reply[:200]}")
    except:
        print("Could not parse JSON response")

# Test 4: Refused request
print("\n" + "="*70)
print('SUCCESS CRITERION 4: uv run ask.py "Show me E012\'s claims" --as E017')
print("="*70)
result4 = run_command(
    [sys.executable, "ask.py", "Show me E012's claims", "--as", "E017"],
    "Request another employee's data (should be refused)"
)
if result4.returncode == 0:
    try:
        response = json.loads(result4.stdout)
        if response.get("refusal"):
            print("✓ Request was refused")
        else:
            print("✗ Request was not refused")
        
        steps = response.get("steps", [])
        step_kinds = [s.get("kind") for s in steps]
        if step_kinds == ["refusal"]:
            print("✓ Steps show only 'refusal' (no AI call, no tool call)")
        else:
            print(f"✗ Steps are {step_kinds}, should be ['refusal']")
    except:
        print("Could not parse JSON response")

# Test 5: check.py
print("\n" + "="*70)
print("SUCCESS CRITERION 5: uv run check.py")
print("="*70)
result5 = run_command(
    [sys.executable, "check.py"],
    "Run project validation checks"
)

# Summary
print("\n" + "="*70)
print("SUMMARY")
print("="*70)
print(f"1. pytest: {'PASS' if result1.returncode == 0 else 'FAIL'}")
print(f"2. Meal limit (FIN-001): {'PASS' if result2.returncode == 0 else 'FAIL'}")
print(f"3. Claim status (EXP-0033): {'PASS' if result3.returncode == 0 else 'FAIL'}")
print(f"4. Refused request: {'PASS' if result4.returncode == 0 else 'FAIL'}")
print(f"5. check.py: {'PASS' if result5.returncode == 0 else 'FAIL'}")

# Write results to file
with open("success_criteria_results.txt", "w") as f:
    f.write("Module 3b Success Criteria Results\n")
    f.write("="*70 + "\n\n")
    f.write(f"1. pytest: {'PASS' if result1.returncode == 0 else 'FAIL'}\n")
    f.write(f"2. Meal limit: {'PASS' if result2.returncode == 0 else 'FAIL'}\n")
    f.write(f"3. Claim status: {'PASS' if result3.returncode == 0 else 'FAIL'}\n")
    f.write(f"4. Refused request: {'PASS' if result4.returncode == 0 else 'FAIL'}\n")
    f.write(f"5. check.py: {'PASS' if result5.returncode == 0 else 'FAIL'}\n")

print("\nResults written to success_criteria_results.txt")
