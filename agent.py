"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import END, StateGraph
from mcp import ClientSession

from model_tools import ai_step, call_model, call_tool, list_tools, tool_reply, tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class AgentState(TypedDict):
    """State for the agent graph."""
    conversation: list[types.Content]
    steps: list[dict]
    ai_calls: int
    input_tokens: int
    output_tokens: int
    total_tokens: int
    tool_results: list[dict]
    reply: str
    last_tool_calls: list  # tool calls from the last AI response


async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    """Answer one message with a LangGraph StateGraph: a model step, a tool step, and a routing edge.

    Start the conversation with the employee's message:
        [types.Content(role="user", parts=[types.Part(text=text)])]
    After the model step, the edge goes to the tool step if the model asked for tools (and fewer
    than MAX_AI_CALLS calls have been made), otherwise it ends. After the tool step, go back to the
    model. Change state only inside the steps; LangGraph ignores state changed in an edge.

    Return a dict with:
    - reply: the model's final text ("" if it stopped at the limit without one);
    - steps: the "What I did" lines in the order they happened (use ai_step() and tool_step());
    - ai_calls, input_tokens, output_tokens, total_tokens: summed over the AI calls;
    - tool_results: a list of {"name": tool name, "data": what the tool returned}.
    """
    
    # Define the model step
    async def model_step_func(state: AgentState) -> AgentState:
        tools = await list_tools(session)
        result = await call_model(state["conversation"], tools)
        
        # Update state
        state["conversation"].append(result["content"])
        state["ai_calls"] += 1
        state["input_tokens"] += result["usage_metadata"]["input_tokens"]
        state["output_tokens"] += result["usage_metadata"]["output_tokens"]
        state["total_tokens"] += result["usage_metadata"]["total_tokens"]
        state["steps"].append(ai_step(state["ai_calls"], result))
        
        if result["text"]:
            state["reply"] = result["text"]
        
        state["last_tool_calls"] = result["tool_calls"]
        
        return state
    
    # Define the tool step
    async def tool_step_func(state: AgentState) -> AgentState:
        tool_calls = state["last_tool_calls"]
        calls_and_results = []
        
        for call in tool_calls:
            start = time.time()
            try:
                result = await call_tool(session, call.name, call.args, asker_id)
                state["tool_results"].append({"name": call.name, "data": result})
                calls_and_results.append((call, result))
            except Exception as e:
                state["tool_results"].append({"name": call.name, "data": e})
                calls_and_results.append((call, e))
                result = e
            
            seconds = round(time.time() - start, 2)
            state["steps"].append(tool_step(call.name, result, seconds))
        
        # Add tool results to conversation
        state["conversation"].append(tool_reply(calls_and_results))
        
        return state
    
    # Define the routing function
    def route_after_model(state: AgentState) -> str:
        if state["ai_calls"] >= MAX_AI_CALLS:
            return END
        
        if state["last_tool_calls"]:
            return "tools"
        
        return END
    
    # Build the graph
    graph = StateGraph(AgentState)
    graph.add_node("model", model_step_func)
    graph.add_node("tools", tool_step_func)
    graph.set_entry_point("model")
    graph.add_conditional_edges("model", route_after_model, {"tools": "tools", END: END})
    graph.add_edge("tools", "model")
    
    # Create initial state
    initial_state: AgentState = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "steps": [],
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "tool_results": [],
        "reply": "",
        "last_tool_calls": [],
    }
    
    # Compile and run
    app = graph.compile()
    final_state = await app.ainvoke(initial_state)
    
    # Return as plain dict
    return dict(final_state)
