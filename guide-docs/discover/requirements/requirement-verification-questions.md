# Requirements Verification Questions — Module 3a

## Question 1: Empty result handling
When an employee has no claims (for example, a new employee, or someone whose employee_id doesn't match any rows in the CSV), what should the tool return?

A. An empty JSON list `[]`  
B. An error message saying "No claims found"  
C. A JSON object with a message field, like `{"message": "No claims found"}`  
D. Other (please describe)

**Recommended:** A — an empty list keeps the return type consistent, and the agent can say "you have no claims" if needed.

**Reason:** Consistent data types make the tool easier to use. The model can check the list length and generate a friendly message if it's empty.

[Answer]:


## Question 2: Error response format
When the tool fails (for example, the asker_id is missing from the request's _meta), how detailed should the error message be?

A. Simple and user-focused, like "Unable to identify who is asking"  
B. Technical and direct, like "Missing asker_id in request _meta"  
C. Include context for debugging, like "get_my_expense_claims requires asker_id in _meta, but it was not provided"  
D. Other (please describe)

**Recommended:** C — this is a tool-to-system error (the desk or test harness failed to pass the asker), not shown to end users, so technical detail helps debugging.

**Reason:** Since this error means the desk's code has a bug (it should always pass asker_id), a clear technical message helps you find the problem quickly.

[Answer]:


## Question 3: Date sorting in case of ties
If two claims have the same expense_date, how should they be ordered?

A. By claim_id ascending (EXP-0027 before EXP-0031)  
B. By claim_id descending (EXP-0031 before EXP-0027)  
C. By submitted_on date, newest submission first  
D. Other (please describe)

**Recommended:** C — submitted_on is the natural tiebreaker: if two expenses happened the same day, show the most recently submitted one first.

**Reason:** This matches how people think: "I just submitted my meal claim from yesterday" should appear at the top.

[Answer]:


## Question 4: CSV file error handling
If `data/expense_claims.csv` is missing or cannot be read, what should the tool do?

A. Return an empty list (treat it like no claims exist)  
B. Raise an error that says the data file is missing  
C. Log a warning and return an empty list  
D. Other (please describe)

**Recommended:** B — a missing file is a system error (the desk is broken), not a normal "no claims" case, so the tool should fail loudly.

**Reason:** If the file is gone, the desk can't work. Returning `[]` would make it look like every employee has zero claims, which is misleading.

[Answer]:


## Question 5: CSV parsing and data validation
If a row in the CSV has a malformed date or missing field, what should happen?

A. Skip that row and return the other valid claims  
B. Raise an error immediately when the bad row is found  
C. Include the row but set the bad field to null or empty string  
D. Other (please describe)

**Recommended:** A — skip bad rows so one corrupt line doesn't break the whole tool. Log a warning to stderr so you know there's a data quality issue.

**Reason:** Real systems have dirty data. Skipping bad rows keeps the tool working while alerting you that something needs fixing in the CSV.

[Answer]:


## Question 6: Amount field data type
The `amount` field in the CSV contains rupee values. Should the tool return them as:

A. Integers (for example, `4200`)  
B. Floats (for example, `4200.0`)  
C. Strings (for example, `"4200"`)  
D. Other (please describe)

**Recommended:** A — if the CSV has whole numbers, return them as integers. The description says "amounts in rupees" with no mention of paise, so integers are simpler and match the data.

**Reason:** Python's csv module reads everything as strings, but converting to int makes the JSON cleaner and matches how the values are stored.

[Answer]:


---

## Assumptions

I am making these assumptions based on the given files and task description:

1. **The CSV structure is fixed:** The CSV has the exact columns shown in `data/expense_claims.csv` (claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on). The tool doesn't need to handle extra or missing columns.

2. **The tool returns all claim fields:** Every field in the CSV (except decided_by, which is empty for pending claims) goes into the JSON output. The test checks for these fields: claim_id, employee_id, expense_date, vendor, category, amount, status, submitted_on.

3. **Dates in the CSV are valid:** The CSV's date fields (expense_date, submitted_on) are already in YYYY-MM-DD format and don't need parsing or conversion.

4. **The tool is read-only:** It returns claims but does not modify, approve, or delete them. That will come in a later module.

5. **Performance is not a concern yet:** With a small CSV (6 rows), reading and filtering the whole file for each request is fine. If the CSV grows to thousands of rows, we'd need a database, but that's out of scope for this module.

6. **The MCP server's logging is already configured:** The existing `search_handbook` tool uses `logger.info()`, which goes to stderr. The new tool will follow the same pattern.

Please fill in the `[Answer]:` line under each question with the letter of your choice (A, B, C, or D) or a description if you pick "Other".
