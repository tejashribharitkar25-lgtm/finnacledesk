"""Manual test runner to check if tests pass."""
import subprocess
import sys

print("Running Module 3b tests...")
print("=" * 60)

result = subprocess.run(
    [sys.executable, "-m", "pytest", "tests/test_module3b.py", "--tb=short", "-v"],
    capture_output=True,
    text=True,
    cwd="c:\\Users\\Admin\\Workspaces\\FinnacleDesk"
)

print(result.stdout)
print(result.stderr)
print("=" * 60)
print(f"Exit code: {result.returncode}")

if result.returncode == 0:
    print("✓ All tests passed!")
else:
    print("✗ Some tests failed")

sys.exit(result.returncode)
