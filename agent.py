"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict, Literal

from google.genai import types
from langgraph.graph import StateGraph, START, END
from mcp import ClientSession

from model_tools import list_tools, call_model, call_tool, tool_reply, ai_step, tool_step as make_tool_step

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
    tools: list[dict]
    asker_id: str
    session: ClientSession


async def model_step(state: AgentState) -> AgentState:
    """Call the AI model with the current conversation and tools."""
    # On first call, try to get tools from the router
    if state["ai_calls"] == 0:
        # Try to call the tool router
        try:
            first_message = state["conversation"][0].parts[0].text
            router_result = await call_tool(
                state["session"],
                "search_tools",
                {"query": first_message, "context": {"asker_id": state["asker_id"]}},
                state["asker_id"]
            )
            # Router returns JSON with list of tools
            if router_result and isinstance(router_result, list) and len(router_result) > 0:
                # Use the router's tools
                state["tools"] = router_result
        except Exception:
            # Router failed or not available, fall back to all tools
            if not state["tools"]:
                state["tools"] = await list_tools(state["session"])
    
    # Call the model
    result = await call_model(state["conversation"], state["tools"])
    
    # Update state
    state["conversation"].append(result["content"])
    state["ai_calls"] += 1
    state["input_tokens"] += result["usage_metadata"]["input_tokens"]
    state["output_tokens"] += result["usage_metadata"]["output_tokens"]
    state["total_tokens"] += result["usage_metadata"]["total_tokens"]
    state["steps"].append(ai_step(state["ai_calls"], result))
    
    return state


async def tools_step(state: AgentState) -> AgentState:
    """Execute the tools the model requested."""
    # Get the last message (the model's response with tool calls)
    last_message = state["conversation"][-1]
    tool_calls = [part.function_call for part in last_message.parts if part.function_call]
    
    # Execute each tool
    calls_and_results = []
    for call in tool_calls:
        start_time = time.time()
        try:
            result = await call_tool(state["session"], call.name, dict(call.args), state["asker_id"])
            calls_and_results.append((call, result))
            elapsed = time.time() - start_time
            state["tool_results"].append({"name": call.name, "data": result})
            state["steps"].append(make_tool_step(call.name, result, elapsed))
        except Exception as error:
            calls_and_results.append((call, error))
            elapsed = time.time() - start_time
            state["tool_results"].append({"name": call.name, "data": error})
            state["steps"].append(make_tool_step(call.name, error, elapsed))
    
    # Add tool results to conversation
    state["conversation"].append(tool_reply(calls_and_results))
    
    return state


def should_continue(state: AgentState) -> Literal["tools", END]:
    """Decide whether to continue to tools, or end."""
    # Hard stop after MAX_AI_CALLS
    if state["ai_calls"] >= MAX_AI_CALLS:
        return END
    
    # Check if the last message has tool calls
    last_message = state["conversation"][-1]
    has_tool_calls = any(part.function_call for part in last_message.parts)
    
    if has_tool_calls:
        return "tools"
    else:
        return END


# Build the graph
graph = StateGraph(AgentState)
graph.add_node("model", model_step)
graph.add_node("tools", tools_step)
graph.add_edge(START, "model")
graph.add_conditional_edges("model", should_continue, {"tools": "tools", END: END})
graph.add_edge("tools", "model")
app = graph.compile()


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
    # Get tools (try router first, fallback to list_tools)
    tools = []
    try:
        router_result = await call_tool(
            session,
            "search_tools",
            {"query": text, "context": {"asker_id": asker_id}},
            asker_id
        )
        if router_result and isinstance(router_result, list) and len(router_result) > 0:
            tools = router_result
    except Exception:
        pass
    
    # Fallback to all tools if router didn't work
    if not tools:
        tools = await list_tools(session)
    
    # Build initial state
    initial_state: AgentState = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "steps": [],
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "tool_results": [],
        "tools": tools,
        "asker_id": asker_id,
        "session": session
    }
    
    # Run the graph
    final_state = await app.ainvoke(initial_state)
    
    # Extract the final reply from the last model message
    reply = ""
    for message in reversed(final_state["conversation"]):
        if message.role == "model":
            # Get text from parts (excluding thoughts)
            reply = "".join(part.text for part in message.parts if part.text and not getattr(part, "thought", False)).strip()
            if reply:
                break
    
    return {
        "reply": reply,
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"]
    }
