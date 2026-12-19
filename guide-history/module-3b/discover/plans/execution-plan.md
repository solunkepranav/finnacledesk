# Execution Plan: Module 3b

## Files to Change (in order)

### 1. `guard.py`
**What:** Implement `refusal_for(text, asker_id)`
**Why first:** Simple, standalone function with no dependencies. Tests can verify it immediately.
**Changes:**
- Add regex pattern to find staff IDs: `[A-Za-z]\d{3}` (case-insensitive)
- Extract all matches from the message text
- Compare each to `asker_id` (case-insensitive)
- Return `{"title": "Access restricted", "reason": "You can only access your own information"}` if any non-asker ID found
- Return `None` if safe (no IDs or only asker's own)

### 2. `finnacle_tool_router_server/` (new directory)
**What:** Create a new MCP server for tool discovery
**Why before agent:** The agent will call it, so it needs to exist and work first.
**Files to create:**
- `finnacle_tool_router_server/__init__.py` (empty)
- `finnacle_tool_router_server/__main__.py` (entry point: runs the server)
- `finnacle_tool_router_server/server.py` (MCP server implementation)

**Changes in server.py:**
- Define a tool catalog with descriptions (search_handbook: "search company policies", get_my_expense_claims: "retrieve employee's expense claims")
- Implement `search_tools(query: str, context: dict)` → scores each tool by keyword match, returns top 3 with schemas
- Implement `get_tool_schema(tool_name: str)` → returns the schema for one tool (useful for debugging)
- Scoring logic: exact tool name match (score 1.0), partial name match (0.7), description match (0.5), keyword overlap (0.3)

### 3. `agent.py`
**What:** Implement `answer(session, text, asker_id)` as a LangGraph StateGraph
**Why last:** Most complex piece, depends on understanding the tool router.
**Changes:**
- Define state TypedDict with: `conversation` (list of Content), `steps` (list of dicts), `ai_calls` (int), `input_tokens`, `output_tokens`, `total_tokens`, `tool_results` (list)
- Create the graph: `StateGraph(AgentState)`
- Add `model_step(state)` node: calls router for tools (first call only), calls `call_model()`, appends response to conversation, updates tokens and ai_calls, appends `ai_step()`
- Add `tool_step(state)` node: for each tool call, calls `call_tool()`, records result and timing, appends `tool_step()`, builds tool_reply message
- Add `should_continue(state)` routing function: if `ai_calls >= 4` → END; if last message has tool_calls → "tools"; else END
- Wire: START → model → should_continue → {tools, END}; tools → model (loop)
- Compile and run with initial state (user message)
- Extract final state and return the dict with reply, steps, tokens, tool_results

### 4. `tests/test_tool_router.py` (new file)
**What:** Unit tests for the tool router MCP server
**Why:** Verify the router works independently before integration
**Tests:**
- `test_search_tools_finds_claims_tool` → query "my expense claims" returns get_my_expense_claims
- `test_search_tools_finds_handbook_tool` → query "company policy" returns search_handbook
- `test_search_tools_scores_exact_match_highest` → query "search_handbook" ranks search_handbook first
- `test_get_tool_schema_returns_schema` → get_tool_schema("search_handbook") returns valid schema
- `test_search_tools_returns_empty_for_irrelevant_query` → query "weather" returns empty or low-scored results

### 5. `tests/test_agent_with_router.py` (new file)
**What:** Integration tests for agent + router
**Why:** Verify the agent uses the router correctly
**Tests:**
- `test_agent_calls_router_before_first_ai_call` → mock router, verify search_tools was called
- `test_agent_uses_filtered_tools` → mock router to return 1 tool, verify only that tool passed to AI
- `test_agent_falls_back_if_router_fails` → mock router to raise error, verify agent uses list_tools() fallback

## Tests to Write

**For guard.py:**
- Already exist in `tests/test_module3b.py` (locked)

**For tool router:**
- New file `tests/test_tool_router.py` with 5 tests (listed above)

**For agent.py:**
- Already exist in `tests/test_module3b.py` (locked)
- New file `tests/test_agent_with_router.py` with 3 tests (listed above)

**Integration:**
- Already exist in `tests/test_module3b.py` (locked)

## What We Will NOT Do

1. **Conversation memory:** Each message is standalone (no history between messages)
2. **Question-back mechanism:** Agent doesn't ask the user for clarification
3. **YAML allow-list:** No configuration file for allowed tools
4. **Embeddings-based search:** Tool router uses simple keyword matching, not vector embeddings (keeping it simple for learning)
5. **Dynamic tool loading:** The router has a hardcoded catalog of the two existing tools
6. **Tool execution in router:** The router only recommends tools; execution stays in the agent via model_tools.call_tool()
7. **Caching:** No caching of router results (each message queries fresh)
8. **Logging/metrics in router:** Basic MCP server only, no advanced observability

## Verification Steps

After each file:
1. Run relevant tests: `uv run pytest tests/test_module3b.py -k <test_name>`
2. For the router: manually test with `uv run python -m finnacle_tool_router_server` (it should start without error)
3. For the agent: run all locked tests: `uv run pytest tests/test_module3b.py`

After all files:
1. `uv run pytest tests/test_module3b.py` → all pass
2. `uv run pytest tests/test_tool_router.py` → all pass
3. `uv run pytest tests/test_agent_with_router.py` → all pass
4. All 5 manual success criteria commands
5. `uv run check.py` → all PASS

## Order Summary

1. guard.py (simplest, no dependencies)
2. finnacle_tool_router_server/ (new MCP server)
3. agent.py (uses the router)
4. tests/test_tool_router.py (verify router independently)
5. tests/test_agent_with_router.py (verify integration)
