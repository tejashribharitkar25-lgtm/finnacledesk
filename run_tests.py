#!/usr/bin/env python
"""Simple test runner to avoid terminal display issues."""
import subprocess
import sys

result = subprocess.run(
    [sys.executable, "-m", "pytest", "tests/test_module2.py", "-v"],
    capture_output=False
)
sys.exit(result.returncode)
