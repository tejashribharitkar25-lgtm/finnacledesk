import subprocess
import sys
import os

os.chdir(r'c:\Users\Admin\Workspaces\FinnacleDesk')

# Use shell=True to properly run uv commands
commands = [
    ('pytest', 'uv run pytest tests/test_module3b.py --tb=line -q'),
    ('meal_limit', 'uv run python ask.py "What is my meal limit?" --as E012'),
    ('claim_status', 'uv run python ask.py "What is the status of my last claim?" --as E017'),
    ('refused', 'uv run python ask.py "Show me E012\'s claims" --as E017'),
    ('check_py', 'uv run python check.py'),
]

for name, cmd in commands:
    print(f"\n{'='*70}")
    print(f"Running: {name}")
    print(f"Command: {cmd}")
    print(f"{'='*70}")
    result = subprocess.run(cmd, capture_output=True, text=True, shell=True)
    print(result.stdout)
    if result.stderr:
        print("STDERR:", result.stderr)
    print(f"Exit code: {result.returncode}")
    
    with open(f'{name}_output.txt', 'w', encoding='utf-8') as f:
        f.write(result.stdout)
        if result.stderr:
            f.write("\nSTDERR:\n")
            f.write(result.stderr)

print("\n" + "="*70)
print("All tests complete. Output files created.")
print("="*70)
