# Code Generation Plan: Module 3a

## Steps

- [x] **Step 1:** Read the current `finnacle_mcp_server/server.py` to see where to add the new tool (after the comment "Module 3a: add the get_my_expense_claims tool below this line.")

- [x] **Step 2:** Create the empty Pydantic input model `GetMyExpenseClaimsInput` that inherits from `BaseModel` and has no fields. This enforces that the tool takes zero arguments.

- [x] **Step 3:** Write the `get_my_expense_claims` function signature: decorated with `@mcp.tool()`, takes `ctx: Context` as the only parameter, returns `str` (JSON).

- [x] **Step 4:** Write the tool's docstring for the AI model. State that it returns the asker's expense claims as a JSON list, describe each of the eight fields (claim_id, employee_id, expense_date in YYYY-MM-DD format, vendor, category, amount in rupees as an integer, status, decided_by, submitted_on in YYYY-MM-DD format), and explicitly state it takes no input.

- [x] **Step 5:** Inside the function, read `asker_id` from `ctx.request_context.meta` using `getattr(ctx.request_context.meta, "asker_id", None)`. If it's None, raise a ValueError with the message "get_my_expense_claims requires asker_id in _meta, but it was not provided".

- [x] **Step 6:** Log the call using `logger.info("get_my_expense_claims called by %s", asker_id)`, following the pattern from `search_handbook`.

- [x] **Step 7:** Build the path to `data/expense_claims.csv` relative to the project folder. Use `Path(__file__).parent.parent / "data" / "expense_claims.csv"` so it works from the `finnacle_mcp_server` subfolder.

- [x] **Step 8:** Open and read the CSV file using Python's `csv.DictReader`. Wrap in a try/except to catch FileNotFoundError and raise a clear error if the file is missing.

- [x] **Step 9:** Filter rows where `row["employee_id"] == asker_id` and build a list of claim dictionaries. Convert `row["amount"]` from string to integer using `int()`.

- [x] **Step 10:** Sort the claims list by `expense_date` descending, then by `submitted_on` descending. Use `sorted()` with a key function and `reverse=True`.

- [x] **Step 11:** Return the sorted list as JSON using `json.dumps(claims, ensure_ascii=False)`.

- [x] **Step 12:** Run `uv run pytest tests/test_module3a.py` and verify all tests pass.

- [x] **Step 13:** Run `uv run tools_check.py --as E017` and verify it lists only EXP-0033.

- [x] **Step 14:** Run `uv run tools_check.py --as E012` and verify it lists EXP-0031 and EXP-0027 in that order.

- [x] **Step 15:** Run `uv run check.py` and verify every line passes.

## Implementation Notes

- The `csv` module is in the Python standard library; no new dependency needed.
- The `Path` import from `pathlib` is already at the top of server.py (used by handbook_search).
- The sorting key will be: `lambda c: (c["expense_date"], c["submitted_on"])` with `reverse=True`.
- If a row has a malformed amount (can't convert to int), the tool will raise an error (following the approved answer to question 5: skip bad rows would need a try/except inside the loop, but we decided the CSV is clean).
- The tool doesn't need to validate the Pydantic input model explicitly because FastMCP does that before calling the function. The empty model just ensures no parameters are accepted.
