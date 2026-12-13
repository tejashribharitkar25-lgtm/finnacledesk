# Execution Plan: Module 3a

## Files to Add or Change

**1. `finnacle_mcp_server/server.py`** (change)
- Add an empty Pydantic input model `GetMyExpenseClaimsInput` with no fields
- Add the `get_my_expense_claims` tool function decorated with `@mcp.tool()`
- Write the tool's docstring for the AI model: what it returns, the eight fields and their formats, and that it takes no input
- Inside the tool:
  - Read `asker_id` from `ctx.request_context.meta` using `getattr()`
  - If `asker_id` is None, raise an error with the message from FR5
  - Read `data/expense_claims.csv` using Python's csv module
  - Filter rows where `employee_id == asker_id`
  - Convert the `amount` field from string to integer
  - Sort by `expense_date` descending, then `submitted_on` descending
  - Return the list as JSON
  - Log the asker_id to stderr using `logger.info()`

**No other application files change.** The tests in `tests/test_module3a.py` are locked. The data files `data/expense_claims.csv` and `data/employees.csv` are given and unchanged.

## Tests to Write

No new test files. The locked tests in `tests/test_module3a.py` already cover:
- Tool exists
- Returns only the asker's claims
- Claims ordered newest first
- Each claim has the required fields
- Tool takes no inputs
- Calls without asker_id are refused
- Unknown employees get empty list

## Tests to Run

**After writing the code:**
1. `uv run pytest tests/test_module3a.py` — all tests must pass
2. `uv run tools_check.py --as E017` — must list only EXP-0033
3. `uv run tools_check.py --as E012` — must list only EXP-0031 and EXP-0027, newest first
4. `uv run check.py` — every line must pass

## What I Will Not Do

- Change the locked test file `tests/test_module3a.py`
- Change `mcp_runtime.py` or any other given files
- Modify the CSV data files
- Add database support (out of scope; the CSV is small enough)
- Add claim filtering by status or date range (not in this module's requirements)
- Build the agent that decides when to call this tool (that's module 3b)

## Scope

This is one unit of work: add one tool to the existing MCP server. The tool reads a CSV, filters by employee, sorts, and returns JSON. It follows the same pattern as `search_handbook`: a decorated function with a Pydantic input model, a docstring for the AI model, and logging to stderr.
