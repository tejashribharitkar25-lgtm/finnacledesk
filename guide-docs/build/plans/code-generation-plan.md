# Module 3b: Code Generation Plan

## Step 1: Fill in `guard.refusal_for()` in `guard.py`
- [x] Import `re` at the top of the file
- [x] Define the staff ID regex pattern: `r'[Ee]\d{3,}'` (E or e followed by at least 3 digits)
- [x] Use `re.findall()` to extract all staff IDs from the text
- [x] Normalize the asker_id to uppercase
- [x] Loop through found IDs: if any (uppercased) does not match the asker's ID, return a refusal dict with a clear title and reason
- [x] If no other employee's ID was found, return None

## Step 2: Define the state TypedDict in `agent.py`
- [x] Import `TypedDict` from `typing`
- [x] Import `Content` from `google.genai.types`
- [x] Define `AgentState` as a TypedDict with fields: `conversation` (list of Content), `steps` (list of dict), `ai_calls` (int), `input_tokens` (int), `output_tokens` (int), `total_tokens` (int), `tool_results` (list of dict), `reply` (str)

## Step 3: Write the model step in `agent.py`
- [x] Define `async def model_step(state: AgentState) -> AgentState`
- [x] Call `await model_tools.list_tools(session)` to get the tools list (session will need to be accessible; we'll pass it via a closure or partial)
- [x] Call `await model_tools.call_model(state["conversation"], tools)` and store the result
- [x] Append `result["content"]` to `state["conversation"]`
- [x] Increment `state["ai_calls"]` by 1
- [x] Add `result["usage_metadata"]` tokens to `state["input_tokens"]`, `state["output_tokens"]`, and `state["total_tokens"]`
- [x] Append `model_tools.ai_step(state["ai_calls"], result)` to `state["steps"]`
- [x] If `result["text"]` is not empty, set `state["reply"] = result["text"]`
- [x] Store `result["tool_calls"]` in state (we'll need this for the routing edge)
- [x] Return the updated state

## Step 4: Write the tool step in `agent.py`
- [x] Define `async def tool_step(state: AgentState) -> AgentState`
- [x] Get the last AI response's tool_calls from state
- [x] For each tool call, call `await model_tools.call_tool(session, call.name, call.args, asker_id)`, catching any exceptions
- [x] Store each tool result in `state["tool_results"]` as `{"name": call.name, "data": result or error}`
- [x] Append `model_tools.tool_step(call.name, result, seconds)` to `state["steps"]` (track time with `time.time()`)
- [x] Build the list of (call, result) tuples and append `model_tools.tool_reply(calls_and_results)` to `state["conversation"]`
- [x] Return the updated state

## Step 5: Write the routing function in `agent.py`
- [x] Define `def route_after_model(state: AgentState) -> str`
- [x] If `state["ai_calls"] >= MAX_AI_CALLS`, return `END`
- [x] Get the last tool_calls from state
- [x] If there are tool_calls, return `"tools"`
- [x] Otherwise return `END`

## Step 6: Build and run the LangGraph in `agent.answer()` in `agent.py`
- [x] Import `StateGraph`, `END` from `langgraph.graph`
- [x] Import `time` for timing tool calls
- [x] Wrap the model step and tool step in functions that have access to `session` and `asker_id` (use closures or bind them)
- [x] Create initial state: conversation with user's message, all counters at 0, empty lists
- [x] Create `StateGraph(AgentState)`
- [x] Add the model node: `graph.add_node("model", model_step_wrapper)`
- [x] Add the tool node: `graph.add_node("tools", tool_step_wrapper)`
- [x] Set entry point: `graph.set_entry_point("model")`
- [x] Add conditional edge from model: `graph.add_conditional_edges("model", route_after_model, {"tools": "tools", END: END})`
- [x] Add edge from tools back to model: `graph.add_edge("tools", "model")`
- [x] Compile: `app = graph.compile()`
- [x] Run: `final_state = await app.ainvoke(initial_state)`
- [x] Return final_state as a plain dict

## Step 7: Fix the tool_calls storage issue
- [x] Add a `last_tool_calls` field to AgentState (list of tool calls)
- [x] In model step, store `result["tool_calls"]` in `state["last_tool_calls"]`
- [x] In tool step, read from `state["last_tool_calls"]`
- [x] In routing function, read from `state["last_tool_calls"]`

## Step 8: Test with the locked tests
- [x] Run `uv run pytest tests/test_module3b.py -v` and check that all tests pass
- [x] If any test fails, read the failure message and fix the issue

