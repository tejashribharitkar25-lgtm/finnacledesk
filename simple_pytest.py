"""Run pytest and save results."""
import subprocess
import sys

result = subprocess.run(
    [sys.executable, "-m", "pytest", "tests/test_module2.py", "-v", "--tb=short"],
    capture_output=True,
    text=True
)

with open("pytest_output.txt", "w", encoding="utf-8") as f:
    f.write(result.stdout)
    f.write(result.stderr)

print("Test output saved to pytest_output.txt")
print(f"Exit code: {result.returncode}")
