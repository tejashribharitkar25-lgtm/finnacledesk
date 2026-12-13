#!/usr/bin/env pwsh
Set-Location $PSScriptRoot
uv run pytest tests/test_module3b.py --tb=line -q
