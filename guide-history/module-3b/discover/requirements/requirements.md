# Requirements: Module 3b - Guard, Agent, and Tool Routing

## Goal

Build an AI agent for FinnacleDesk that uses a tool-calling loop: the AI model decides which tool to call, the desk calls it, and the model answers from the results. Add two guardrails enforced in code (not just prompts), and add a tool routing MCP server that helps the agent discover the best tools for each question.

## Functional Requirements

### FR1: Guard against unauthorized access
The guard function detects when a message asks about another employee's data and refuses it before any AI call happens.
- **Pattern:** Staff IDs are one letter (case-insensitive) + exactly 3 digits (E012, e012, E013)
- **Rule:** Refuse if ANY staff ID other than the asker's appears in the message
- **Refusal format:** Return `{"title": "...", "reason": "..."}` with a clear, generic message like "You can only access your own information"
- **Pass-through:** Return `None` if the message is safe (no IDs, or only the asker's own ID)

### FR2: Agent loop with tool calling
The agent runs a LangGraph StateGraph with three components:
- **Model step (node):** Calls Gemini with the conversation and available tools; appends its response to conversation; records an AI step
- **Tool step (node):** Executes each tool the model requested; appends tool results to conversation; records a tool step for each
- **Routing (edge):** After model, go to tools if it asked for any (and under limit), else end. After tools, go back to model.

### FR3: Stop after 4 AI calls
The agent must stop after 4 AI calls to prevent a confused model from looping and spending money.
- **Check location:** In the routing edge after each model call
- **Behavior:** If 4 AI calls have been made, end the graph (even if the model asked for more tools)
- **Result:** The final answer may be empty if the model never gave text; that's acceptable

### FR4: Return structured results
The agent returns a dict with:
- `reply`: The model's final text answer (empty string if stopped at limit without one)
- `steps`: List of step dicts in the order they happened (AI call, tool call(s), AI call, ...)
- `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`: Summed across all AI calls
- `tool_results`: List of `{"name": tool_name, "data": tool_data}` for handler's citation logic

### FR5: Tool routing MCP server
A new MCP server (`finnacle_tool_router_server`) that helps the agent find relevant tools through semantic search.
- **Tool: `search_tools(query: str, context: dict)`**: Returns a ranked list of tool names and schemas that match the query
- **Tool: `get_tool_schema(tool_name: str)`**: Returns the full schema for one tool
- **Search method:** Uses keyword matching and simple scoring (exact match > partial match > description match)
- **Integration:** The agent calls `search_tools` before the first AI call, then uses only the returned tools instead of all tools

### FR6: Agent uses tool router
The agent integrates the tool router to reduce token usage:
- Call `search_tools(text, {"asker_id": asker_id})` at the start
- If the router returns tools, use those; if it fails or returns empty, fall back to `list_tools()` (all tools)
- Pass the filtered tool list to every AI call in the conversation

## Guardrails (enforced in code)

### GR1: No cross-employee access
Code enforcement: `guard.refusal_for()` uses a regex to find all staff IDs (pattern `[A-Za-z]\d{3}`), compares them to `asker_id` (case-insensitive), and returns a refusal dict if any mismatch is found. This runs in `handler.py` before the agent, so a refused message never reaches the AI model.

### GR2: Maximum AI call limit
Code enforcement: The agent's state tracks `ai_calls` (integer counter). The routing edge checks `if state["ai_calls"] >= 4: return END`. This is a hard stop: LangGraph ends the graph, the model cannot talk its way past it.

## How Each Requirement Will Be Tested

**FR1 (Guard):**
- Pytest: `test_the_guard_refuses_another_employees_id` with E012, e012, E013 (must refuse for E017)
- Pytest: `test_the_guard_lets_through_no_id_or_the_askers_own` (must pass)
- Manual: `uv run ask.py "Show me E012's claims" --as E017` → refused, no AI call, no tool call

**FR2 (Agent loop):**
- Pytest: `test_the_agent_calls_the_tool_then_answers` → ai_calls == 2, reply present, tool ran
- Pytest: `test_the_steps_are_in_the_order_they_happened` → kinds == ["ai", "tool", "ai"]

**FR3 (Stop limit):**
- Pytest: `test_the_agent_stops_after_four_ai_calls` with a fake model that loops forever → max 4 calls

**FR4 (Structured return):**
- Pytest: `test_the_tokens_are_added_up` → input, output, total tokens match sum
- Pytest: Check `result["reply"]`, `result["steps"]`, `result["tool_results"]` are present

**FR5 (Tool router MCP server):**
- Manual: Call the router directly via `uv run python -m finnacle_tool_router_server` and check it starts
- Unit test (new file): `test_search_tools_returns_relevant_tools` → query "my claims" returns `get_my_expense_claims`
- Unit test: `test_search_tools_scores_exact_match_higher` → "search handbook" ranks `search_handbook` first

**FR6 (Agent uses router):**
- Integration test (new file): Mock the router to return one tool, verify agent only uses that tool
- Manual: `uv run ask.py "What is my meal limit?" --as E012` → still cites FIN-001 (router doesn't break existing behavior)

**Integration:**
- Pytest: `test_two_messages_in_a_row_through_the_chat_page` → both succeed with correct answers
- Manual: All 5 success criteria commands pass
- `uv run check.py` → all lines PASS
