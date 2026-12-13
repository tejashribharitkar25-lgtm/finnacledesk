# Module 3b: Requirements

## Goal

Add an AI agent to FinnacleDesk that can decide which tools to call, with a guard that refuses questions about other employees' data before any AI call happens.

## Functional Requirements

### FR1: The guard refuses other employees' staff IDs

The guard examines the message text before any AI or tool call. If the text contains a staff ID (the letter E followed by at least 3 digits, like E012 or e012, case-insensitive) that does not match the asker's own ID, the guard returns a refusal dict with a title and a reason. Otherwise it returns None and the message continues to the agent.

**Test:** `test_the_guard_refuses_another_employees_id` checks that "Show me E012's claims" from E017 is refused, and `test_the_guard_lets_through_no_id_or_the_askers_own` checks that a message with no ID or the asker's own ID (E017 from E017) passes through.

### FR2: A refused message makes no AI or tool call

When the guard refuses a message, `handler.py` returns the refusal immediately. The agent never runs, so no AI call happens and no tool is invoked. This guardrail is enforced in code, not in a prompt.

**Test:** `test_a_refused_message_makes_no_ai_call_and_no_tool_call` checks that the fake model's call count is 0 and the steps list contains only one step of kind "refusal".

### FR3: The agent loops until the model answers or hits the limit

The agent is a LangGraph StateGraph with three parts: a model step that calls Gemini, a tool step that calls the requested MCP tools, and a routing edge that decides where to go next. After the model step, if the model asked for tools and fewer than 4 AI calls have been made, the edge routes to the tool step. After the tool step, the edge always routes back to the model. If the model returns text without tool calls, or if 4 AI calls have been made, the edge ends the graph.

**Test:** `test_the_agent_calls_the_tool_then_answers` checks that one tool call and two AI calls happen (model asks for tool, tool runs, model answers). `test_the_agent_stops_after_four_ai_calls` checks that a model that never stops asking for tools is cut off at 4 AI calls.

### FR4: The answer includes steps, tokens and tool results

The agent returns a dict with the reply text, the list of steps in the order they happened (each AI call and each tool call), the total tokens across all AI calls, and the list of tool results (name and data for each tool that ran).

**Test:** `test_the_steps_are_in_the_order_they_happened` checks the steps list is `["ai", "tool", "ai"]`. `test_the_tokens_are_added_up` checks that two AI calls with 100 input + 20 output each sum to 200 input, 40 output, 240 total.

## Guardrails (what must never happen)

### G1: Another employee's data is never sent to the AI model

The guard runs before the agent. A message mentioning another employee's staff ID is refused at that point, so the text never reaches the model and no tool call happens. This prevents the model from being tricked by a clever prompt into revealing another person's data.

**How code enforces it:** `handler.py` calls `guard.refusal_for(text, asker_id)` and returns a refusal response if it is not None, before `agent.answer()` is ever called. The guard uses a regex to find staff IDs in the text and compares them (case-insensitive) to the asker's ID.

**Test:** `test_a_refused_message_makes_no_ai_call_and_no_tool_call` confirms the model's call count is 0 when the guard refuses.

### G2: The agent stops after 4 AI calls

A confused or misbehaving model might ask for tools in an endless loop. The agent enforces a hard limit: after the 4th AI call, the routing edge ends the graph, even if the model is still asking for tools. This prevents runaway costs.

**How code enforces it:** The state tracks `ai_calls` (incremented in the model step). The routing edge checks `state["ai_calls"] >= MAX_AI_CALLS` and routes to END if true. MAX_AI_CALLS is set to 4 in `agent.py`.

**Test:** `test_the_agent_stops_after_four_ai_calls` gives the agent a fake model that asks for tools 100 times, and checks that the model's call count and the state's ai_calls are both <= 4.

## How Requirements Will Be Tested

Each requirement maps to one or more tests in `tests/test_module3b.py`. That file is locked, so the tests cannot be changed to fit the code; the code must pass them as written.

The success criteria add four manual checks with `ask.py` and `check.py` to confirm the agent works through the real MCP server and the real Gemini model, not only with fakes.

