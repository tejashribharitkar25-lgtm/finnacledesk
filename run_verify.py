"""Run verify_index and capture output."""
import subprocess
import sys

result = subprocess.run(
    [sys.executable, "verify_index.py"],
    capture_output=True,
    text=True
)

output = result.stdout + result.stderr
print(output)

with open("verify_output.txt", "w", encoding="utf-8") as f:
    f.write(output)
