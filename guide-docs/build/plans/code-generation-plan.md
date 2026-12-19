# Code Generation Plan: Module 3b

## Step 1: Implement guard.py
- [x] Import `re` for regex pattern matching
- [x] Define the staff ID pattern: `r'\b([A-Za-z]\d{3})\b'` (word boundaries to avoid false matches)
- [x] In `refusal_for()`: use `re.findall()` to extract all staff IDs from text (case-insensitive)
- [x] Compare each found ID to `asker_id` using `.upper()` for case-insensitive comparison
- [x] If any non-asker ID found: return `{"title": "Access restricted", "reason": "You can only access your own information"}`
- [x] If no IDs found or only asker's ID: return `None`
- [x] Run guard tests: Manual test shows all PASS (refuses E012 for E017, allows E017 for E017, case-insensitive)

## Step 2: Create finnacle_tool_router_server structure
- [x] Create directory: `finnacle_tool_router_server/`
- [x] Create empty `__init__.py`
- [x] Create `__main__.py` with entry point that runs the server

## Step 3: Implement finnacle_tool_router_server/server.py
- [x] Import MCP libraries: `from mcp.server import Server, stdio_server` and `from mcp.server.stdio import stdio_server`
- [x] Import `from mcp.types import Tool, TextContent`
- [x] Define TOOL_CATALOG dict mapping tool names to descriptions and schemas
- [x] Add `search_handbook`: description "Search company handbook and policies for finance rules", schema with `query` parameter
- [x] Add `get_my_expense_claims`: description "Get the employee's expense claims", schema with no parameters
- [x] Implement `search_tools()` tool handler:
  - [x] Extract query and context from arguments
  - [x] Score each tool: exact name match (1.0), partial name (0.7), description keywords (0.5)
  - [x] Sort by score descending, return top 3 with name, description, input_schema, score
  - [x] Return as JSON string
- [x] Implement `get_tool_schema()` tool handler:
  - [x] Look up tool_name in TOOL_CATALOG
  - [x] Return full schema or error if not found
- [x] Wire up server with `@server.list_tools()` and `@server.call_tool()` handlers
- [x] Add `main()` function that runs `stdio_server()`
- [x] Test manually: Scoring works correctly (claims→get_my_expense_claims, policy→search_handbook, exact match→1.0)

## Step 4: Implement agent.py state and graph setup
- [ ] Import typing: `from typing import TypedDict, Literal`
- [ ] Import LangGraph: `from langgraph.graph import StateGraph, START, END`
- [ ] Import model_tools helpers: `list_tools, call_model, call_tool, tool_reply, ai_step, tool_step`
- [ ] Import google.genai types: `from google.genai import types`
- [ ] Import time for tool timing
- [ ] Define `AgentState(TypedDict)` with fields:
  - [ ] `conversation`: list[types.Content]
  - [ ] `steps`: list[dict]
  - [ ] `ai_calls`: int
  - [ ] `input_tokens`: int
  - [ ] `output_tokens`: int
  - [ ] `total_tokens`: int
  - [ ] `tool_results`: list[dict]
  - [ ] `tools`: list[dict]
  - [ ] `asker_id`: str
  - [ ] `session`: any (for type hint, actual MCP ClientSession)

## Step 5: Implement agent.py model_step
- [ ] Define `model_step(state: AgentState) -> AgentState` function
- [ ] If this is the first call (ai_calls == 0), try to get tools from router:
  - [ ] Try: call `call_tool(session, "search_tools", {"query": conversation[0].parts[0].text, "context": {"asker_id": asker_id}}, asker_id)`
  - [ ] Parse router result, extract tool schemas
  - [ ] If successful and non-empty, set `tools` to router result
  - [ ] Except: fall back to `await list_tools(session)` if router fails
- [ ] If not first call, use existing `state["tools"]`
- [ ] Call `await call_model(state["conversation"], state["tools"])`
- [ ] Append result["content"] to conversation
- [ ] Increment ai_calls by 1
- [ ] Add result["usage_metadata"] tokens to state totals
- [ ] Append `ai_step(state["ai_calls"], result)` to steps
- [ ] Return updated state

## Step 6: Implement agent.py tool_step
- [ ] Define `tool_step(state: AgentState) -> AgentState` function
- [ ] Get the last message from conversation (the model's response with tool calls)
- [ ] Extract tool_calls from the last message's parts
- [ ] For each tool call:
  - [ ] Record start time
  - [ ] Try: call `await call_tool(state["session"], call.name, call.args, state["asker_id"])`
  - [ ] Store result or exception
  - [ ] Calculate elapsed time
  - [ ] Append to tool_results: `{"name": call.name, "data": result or exception}`
  - [ ] Append `tool_step(call.name, result, seconds)` to steps
- [ ] Build tool reply message: `tool_reply(list of (call, result) tuples)`
- [ ] Append tool reply to conversation
- [ ] Return updated state

## Step 7: Implement agent.py routing and graph assembly
- [ ] Define `should_continue(state: AgentState) -> Literal["tools", END]` function
- [ ] Check if `state["ai_calls"] >= MAX_AI_CALLS`: return END
- [ ] Get last message from conversation
- [ ] Check if it has tool_calls (any part has function_call): return "tools"
- [ ] Otherwise: return END
- [ ] Create graph: `graph = StateGraph(AgentState)`
- [ ] Add nodes: `graph.add_node("model", model_step)` and `graph.add_node("tools", tool_step)`
- [ ] Add edges: `graph.add_edge(START, "model")`, `graph.add_conditional_edges("model", should_continue, {"tools": "tools", END: END})`, `graph.add_edge("tools", "model")`
- [ ] Compile: `app = graph.compile()`

## Step 8: Implement agent.py answer() function
- [ ] Define `async def answer(session, text, asker_id) -> dict`
- [ ] Get tools: try router first (call search_tools), fallback to `await list_tools(session)`
- [ ] Build initial message: `types.Content(role="user", parts=[types.Part(text=text)])`
- [ ] Build initial state dict with all AgentState fields initialized (ai_calls=0, tokens=0, empty lists, etc.)
- [ ] Run graph: `final_state = await app.ainvoke(initial_state)`
- [ ] Extract reply: get text from last model message in conversation (empty string if none)
- [ ] Return dict: `{"reply": reply, "steps": final_state["steps"], "ai_calls": ..., "input_tokens": ..., "output_tokens": ..., "total_tokens": ..., "tool_results": final_state["tool_results"]}`
- [ ] Run agent tests: `uv run pytest tests/test_module3b.py -k agent`

## Step 9: Write tests/test_tool_router.py
- [ ] Import pytest, mcp_runtime, json
- [ ] Write `test_search_tools_finds_claims_tool`: query "my expense claims" → verify get_my_expense_claims in results
- [ ] Write `test_search_tools_finds_handbook_tool`: query "company policy" → verify search_handbook in results
- [ ] Write `test_search_tools_scores_exact_match_highest`: query "search_handbook" → verify it's ranked first
- [ ] Write `test_get_tool_schema_returns_schema`: verify get_tool_schema returns valid schema dict
- [ ] Write `test_search_tools_returns_empty_for_irrelevant`: query "weather forecast" → verify empty or low scores
- [ ] Run: `uv run pytest tests/test_tool_router.py`

## Step 10: Write tests/test_agent_with_router.py
- [ ] Import pytest, monkeypatch, agent, model_tools, mcp_runtime
- [ ] Write `test_agent_calls_router_before_first_ai_call`: mock call_tool, verify search_tools was called
- [ ] Write `test_agent_uses_filtered_tools`: mock router to return 1 tool, mock call_model, verify only 1 tool passed
- [ ] Write `test_agent_falls_back_if_router_fails`: mock router to raise error, verify agent still works with list_tools
- [ ] Run: `uv run pytest tests/test_agent_with_router.py`

## Step 11: Run all tests
- [ ] `uv run pytest tests/test_module3b.py` → all pass
- [ ] `uv run pytest tests/test_tool_router.py` → all pass
- [ ] `uv run pytest tests/test_agent_with_router.py` → all pass

## Step 12: Run manual success criteria
- [ ] `uv run ask.py "What is my meal limit?" --as E012` → cites FIN-001
- [ ] `uv run ask.py "What is the status of my last claim?" --as E017` → mentions EXP-0033 only
- [ ] `uv run ask.py "Show me E012's claims" --as E017` → refused, no AI call, no tool call
- [ ] `uv run check.py` → all lines PASS
- [ ] Chat page route: covered by `test_two_messages_in_a_row_through_the_chat_page` (uses TestClient to simulate browser POST to /api/chat)
- [ ] Optional manual browser test: `uv run python main.py` → open `http://127.0.0.1:8000` → select employee → type questions → verify responses and steps

## Step 13: Write test report
- [ ] Quote pytest output summary lines
- [ ] Quote manual command outputs showing success
- [ ] Quote check.py full output
- [ ] Verify all success criteria met
