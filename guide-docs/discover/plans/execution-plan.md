# Module 3b: Execution Plan

## Files to Change

### 1. `guard.py`
Fill in `refusal_for(text, asker_id)`. This function:
- Uses a regex to find all staff IDs in the text (the pattern `[Ee]\d{3,}` matches E or e followed by at least 3 digits)
- Normalizes found IDs to uppercase for comparison
- Compares each found ID to the asker's ID (also uppercase)
- If any found ID does not match the asker's, returns `{"title": "...", "reason": "..."}`
- Otherwise returns None

### 2. `agent.py`
Fill in `answer(session, text, asker_id)`. This function:
- Defines a TypedDict for the graph state with fields: conversation (list of Gemini Content objects), steps (list of step dicts), ai_calls (int), input_tokens, output_tokens, total_tokens (all int), tool_results (list of dicts), and reply (str)
- Defines a model step (async function) that calls `list_tools()` and `call_model()`, appends the model's Content to the conversation, increments ai_calls, adds tokens to the totals, appends an ai_step to steps, and updates reply if the model returned text
- Defines a tool step (async function) that calls each requested tool with `call_tool()`, appends the tool results to tool_results, appends a tool_step for each to steps, and appends a tool_reply Content to the conversation
- Defines a routing function that returns "tools" if the last AI response has tool_calls and ai_calls < MAX_AI_CALLS, otherwise END
- Builds a StateGraph, adds the two steps, sets the entry point to the model step, adds a conditional edge from model to tools or END, and adds an edge from tools back to model
- Compiles and runs the graph with the initial state (conversation starts with the user's message, all counters at 0)
- Returns the final state as a dict

## Tests to Run

All tests are in the locked file `tests/test_module3b.py`:
- Guard tests: refuse other IDs, allow no ID or the asker's own, refused message makes no AI or tool call
- Agent tests: calls tool then answers, steps in order, tokens summed, stops after 4 calls
- Integration test: two messages in a row through the chat route

After the code passes those tests, run:
- `uv run ask.py "What is my meal limit?" --as E012` (should cite FIN-001 from the handbook)
- `uv run ask.py "What is the status of my last claim?" --as E017` (should mention EXP-0033)
- `uv run ask.py "Show me E012's claims" --as E017` (should be refused with no AI or tool call)
- `uv run check.py` (the project's linter and type-checker)

## What We Will Not Do

- **Conversation memory:** Each message is independent; no history is kept between calls to `answer()`. The full build has this.
- **Questions back to the user:** If the model cannot answer, it says so. No follow-up questions are asked.
- **Allow-list for staff IDs:** The guard refuses all other employee IDs. An allow-list (for managers who may see their team's claims) is in the full build.
- **Tool retries on error:** If a tool fails, the error is passed to the model as-is. No automatic retry.
- **Streaming:** The agent waits for each AI call to complete. Streaming tokens is not part of this module.

