# Module 3b: Requirements Questions

## Question 1: Staff ID pattern matching in the guard

The guard must detect staff IDs like E012 or e012 in the message text. How strict should the pattern be?

**Options:**
- **A. Match exactly E followed by digits (E012, e012), case-insensitive** ✓ Recommended
- B. Also catch partial patterns like "E12" (without leading zero)
- C. Match any letter followed by digits (A123, B456, etc.)
- D. Other (please describe)

**Why A:** The tests show E012, e012, E013 as examples. Staff IDs follow one format (E + digits), and false positives from other patterns (like "E5" for "every 5 days") would annoy users. Case-insensitive handles how people type.

[Answer]:A


## Question 2: What if a message mentions multiple staff IDs?

A message might say "Compare E012's claims with E017's claims". Should the guard:

**Options:**
- **A. Refuse if ANY staff ID in the message is not the asker's** ✓ Recommended
- B. Refuse only if ALL staff IDs are different from the asker's
- C. Allow if the asker's own ID is also mentioned
- D. Other (please describe)

**Why A:** The guardrail says "a question about another employee's claims is refused", meaning any mention of another person's ID triggers refusal. The test `"Show me E012's claims" --as E017` confirms this.

[Answer]:A


## Question 3: How many digits should a staff ID have?

The examples show E012 (3 digits). Should the pattern:

**Options:**
- **A. Match E + at least 3 digits (E012, E0123, etc.)** ✓ Recommended
- B. Match E + exactly 3 digits only
- C. Match E + 1 or more digits (E1, E12, E012, etc.)
- D. Other (please describe)

**Why A:** The examples all have 3+ digits. Matching "at least 3" prevents false positives from casual text ("E5" or "E2E mapping") while catching real IDs. If IDs are always exactly 3 digits in this company, B would work too, but A is safer.

[Answer]:A


## Question 4: LangGraph state structure

The agent returns ai_calls, tokens, steps, tool_results and reply. Should the state:

**Options:**
- **A. Use a TypedDict with all these fields, updated by each step** ✓ Recommended
- B. Use a Pydantic model for validation
- C. Use a plain dict
- D. Other (please describe)

**Why A:** TypedDict gives type hints for the editor and type-checker without runtime overhead. The tests expect a dict with specific keys. Pydantic adds weight for a simple internal structure.

[Answer]:A


## Question 5: When should the routing edge end the agent?

The agent should stop after the model's text answer OR after 4 AI calls. The edge decides this:

**Options:**
- **A. End if no tool_calls in the last AI response OR if ai_calls >= MAX_AI_CALLS** ✓ Recommended
- B. End only when ai_calls >= MAX_AI_CALLS, ignore the answer
- C. End only when the model returns text, ignore the call limit
- D. Other (please describe)

**Why A:** The agent answers when the model gives text instead of tool calls, but must also stop at the limit to prevent runaway loops. Both conditions are guardrails.

[Answer]:A


## Question 6: Where should token counting happen?

Each AI call returns usage_metadata. Where should tokens be summed?

**Options:**
- **A. In the model step, adding to state each time** ✓ Recommended
- B. In a separate counting step after each AI call
- C. Outside the graph, after it finishes
- D. Other (please describe)

**Why A:** The model step has the usage_metadata, so it's natural to sum there. Doing it outside means iterating the steps again. A separate step adds complexity for no gain.

[Answer]:A


---

## Assumptions

1. **Staff IDs are always uppercase E + digits in the data**, but users may type them in lowercase (e012), so the guard normalizes to uppercase for comparison.

2. **The agent runs in one async function** that builds and runs the graph, then returns the final state as a dict. No conversation state is kept between messages (the prompt says memory is in the full build only).

3. **The MCP session is passed into the agent** and used in the tool step to call tools. The model step does not need the session.

4. **LangGraph 1.2.16 is confirmed correct** (I will not check PyPI unless you ask, since the prompt trusts the pinned version).

5. **Tool errors are caught and returned** so the model sees them and can respond, rather than crashing the agent.

6. **The refusal message is clear and polite**, explaining why the request cannot be fulfilled, since employees will read it.

