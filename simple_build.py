"""Run build_index and capture output."""
import subprocess
import sys

result = subprocess.run(
    [sys.executable, "build_index.py"],
    capture_output=True,
    text=True
)

with open("build_output2.txt", "w", encoding="utf-8") as f:
    f.write(result.stdout)
    f.write(result.stderr)

print("Build output saved to build_output2.txt")
# Print last 20 lines
lines = (result.stdout + result.stderr).split('\n')
for line in lines[-20:]:
    print(line)
