# Requirements: get_my_expense_claims Tool

## Goal
Add a secure tool to the MCP server that returns an employee's own expense claims. The tool enforces the critical security rule: an employee can only see their own claims, never anyone else's. The system (the desk) tells the tool who is asking; the AI model has no way to name an employee.

## Functional Requirements

**FR1: Return only the asker's claims**  
The tool returns a JSON list of expense claims belonging to the employee identified by `asker_id` in the request's `_meta`. If the asker has no claims, return an empty list `[]`.  
*Test:* Call the tool as E017 and verify only EXP-0033 is returned. Call as E012 and verify only EXP-0031 and EXP-0027 are returned. Call as E999 (unknown employee) and verify an empty list is returned.

**FR2: Sort claims newest first**  
Claims are ordered by `expense_date` descending (most recent expense first). If two claims have the same `expense_date`, order by `submitted_on` descending (most recently submitted first).  
*Test:* Call the tool as E012 and verify EXP-0031 (expense_date 2026-12-02) comes before EXP-0027 (expense_date 2026-11-20).

**FR3: Include all claim fields**  
Each claim in the JSON list includes: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount` (as an integer in rupees), `status`, `decided_by`, and `submitted_on`. Dates are in YYYY-MM-DD format.  
*Test:* Call the tool as E017, check that the returned claim has all eight fields with the correct values and types from `data/expense_claims.csv`.

**FR4: No inputs to the tool**  
The tool accepts zero arguments. A Pydantic model with no fields enforces this. The AI model cannot pass an employee ID or any other parameter.  
*Test:* Inspect the tool's `inputSchema` from `session.list_tools()` and verify it has no properties.

**FR5: Fail if asker is unknown**  
If `asker_id` is missing from the request's `_meta`, raise an error with the message: "get_my_expense_claims requires asker_id in _meta, but it was not provided".  
*Test:* Call the tool without passing `meta` and verify it returns `isError: true` with the expected message.

**FR6: Fail if CSV file is missing**  
If `data/expense_claims.csv` does not exist or cannot be read, raise an error that says the data file is missing.  
*Test:* Rename the CSV temporarily, call the tool, and verify it raises an error (not an empty list).

## Guardrails

**G1: Identity comes from the system, never from the model**  
The tool reads `asker_id` from `ctx.request_context.meta` using `getattr(ctx.request_context.meta, "asker_id", None)`. The meta is an object, not a dictionary. The tool has no input parameters, so the AI model has no way to specify an employee. This design prevents prompt injection: even if a user asks "show me claims for employee E012", the model cannot pass that ID to the tool.  
*Enforcement:* The tool function signature has only `ctx: Context` as a parameter. The Pydantic input model is empty. Code review confirms `asker_id` is read from `meta`, never from function arguments.

**G2: One employee's data stays invisible to others**  
The tool filters claims by `employee_id == asker_id` before returning any data. No code path returns claims belonging to a different employee.  
*Enforcement:* The filter `row["employee_id"] == asker_id` is applied before any claim is added to the result list. Code review and tests confirm this.

**G3: Logging reveals no sensitive data**  
The tool logs only the `asker_id` (like "get_my_expense_claims called by E017") to stderr. It does not log claim details, amounts, or vendors, which could be sensitive.  
*Enforcement:* Code review confirms `logger.info()` calls log only the asker ID, following the pattern in `search_handbook`.

## How Each Requirement is Tested

- **FR1, FR2, FR3:** `tests/test_module3a.py` has three tests that call the tool as different employees and check the returned claim IDs, ordering, and fields. `tools_check.py --as E017` and `tools_check.py --as E012` verify the results manually.
- **FR4:** `test_the_tool_takes_no_inputs()` inspects the tool's schema and fails if any input properties exist.
- **FR5:** `test_a_call_with_no_asker_is_refused()` calls the tool without `meta` and checks for the error message.
- **FR6:** This is a manual test: rename `data/expense_claims.csv`, run `tools_check.py --as E012`, confirm it raises a file-not-found error, then restore the file.
- **G1, G2:** Code review during the approval step confirms the tool reads `asker_id` from `meta` and filters by `employee_id`.
- **G3:** Code review confirms logging uses `logger.info()` and logs only the asker ID.
