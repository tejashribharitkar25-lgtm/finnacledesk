"""Quick test to verify the guard and agent work."""

import guard
import sys

# Test the guard
print("Testing guard...")

# Should refuse E012 from E017
refusal = guard.refusal_for("Show me E012's claims", "E017")
if refusal and refusal.get("title") and refusal.get("reason"):
    print(f"✓ Guard refuses other employee's ID: {refusal['title']}")
else:
    print("✗ Guard should refuse E012 from E017")
    sys.exit(1)

# Should allow E017 from E017
refusal = guard.refusal_for("Show me E017's claims", "E017")
if refusal is None:
    print("✓ Guard allows asker's own ID")
else:
    print("✗ Guard should allow E017 from E017")
    sys.exit(1)

# Should allow no ID
refusal = guard.refusal_for("What is the status of my last claim?", "E017")
if refusal is None:
    print("✓ Guard allows message with no ID")
else:
    print("✗ Guard should allow message with no ID")
    sys.exit(1)

# Test case insensitive
refusal = guard.refusal_for("show me e012's claims", "E017")
if refusal:
    print("✓ Guard handles lowercase IDs (e012)")
else:
    print("✗ Guard should refuse e012 from E017")
    sys.exit(1)

print("\nAll guard tests passed!")
print("\nTo test the agent, run: uv run pytest tests/test_module3b.py")
