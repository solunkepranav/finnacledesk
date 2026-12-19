# Requirements Verification Questions: Module 3b

## Questions

### 1. Staff ID format and case sensitivity
The guard must detect staff IDs like E012 or e012. Should the guard also catch partial matches (like "E01" or "E0123") or only exact 4-character patterns (letter + 3 digits)?

**Options:**
- A. Only exact format: one letter + exactly 3 digits (E012, e012)
- B. Any letter + 3 or more digits (catches E0123, E01)
- C. Other (please describe)

**Recommended:** A
**Why:** The tests show E012 and e012 as examples. Being strict avoids false positives (like "E1" in "STEP 1" or "Section E").

[Answer]: A

---

### 2. Multiple staff IDs in one message
If a message contains multiple staff IDs (e.g., "Compare E012's and E013's claims"), should the guard:

**Options:**
- A. Refuse if ANY non-asker ID appears
- B. Refuse only if ALL IDs are non-asker
- C. Count how many and refuse if more than N non-asker IDs
- D. Other (please describe)

**Recommended:** A
**Why:** Simplest and most secure: any attempt to access another employee's data is blocked.

[Answer]: A

---

### 3. The refusal message wording
When refusing, what level of detail should the reason contain?

**Options:**
- A. Generic: "You can only access your own information"
- B. Specific: "You asked about E012, but you are E017"
- C. Minimal: "Access denied"
- D. Other (please describe)

**Recommended:** A
**Why:** Clear to the user, without echoing potentially sensitive IDs back in the response.

[Answer]: A

---

### 4. LangGraph state structure
The agent state needs to track conversation, steps, tokens, and tool results. Should we:

**Options:**
- A. Use a TypedDict with explicit fields for each piece of state
- B. Use a simple dict with dynamic keys
- C. Use a Pydantic model for validation
- D. Other (please describe)

**Recommended:** A
**Why:** TypedDict gives type hints and clarity without the overhead of Pydantic, matching the classroom pattern.

[Answer]: A

---

### 5. Tool execution error handling
If a tool call fails (e.g., MCP server error), should the agent:

**Options:**
- A. Stop immediately and return an error
- B. Pass the error to the model and let it decide what to do next
- C. Retry the tool once, then pass error to model
- D. Other (please describe)

**Recommended:** B
**Why:** The model can explain the failure to the user gracefully, or try a different tool. Tests show tool_step() already handles errors.

[Answer]: B

---

### 6. When exactly does the agent stop?
The rule is "stop after 4 AI calls". Should this be:

**Options:**
- A. Stop AFTER the 4th AI call completes (so max 4 calls happen)
- B. Stop BEFORE making a 5th AI call (same result, different logic)
- C. Other (please describe)

**Recommended:** A
**Why:** Clearer semantically: "you get 4 calls". The check happens at the routing edge.

[Answer]: A

---

### 7. Tool discovery MCP server (from your earlier question)
You mentioned building an MCP server that helps the agent find the right tool through semantic search. Should we:

**Options:**
- A. Build it now as part of Module 3b (adds a new MCP server for tool routing)
- B. Keep it out of scope for this module, suggest it at the end for a future module
- C. Build a simple version: the agent asks the routing server "which tool for this question?" before each AI call
- D. Other (please describe)

**Recommended:** B
**Why:** The module prompt says "Keep it to these two functions" and the checklist says only guard.py and agent.py should change. A tool routing MCP server is a great idea but would add:
- A new MCP server (finnacle_tool_router_server)
- Changes to how the agent lists/selects tools
- More complexity than the 2-function scope allows

This is perfect for a **future module** where you extend the agent with more sophisticated tool selection. Right now, the agent just gets all tools from `list_tools()` and passes them to Gemini, which does the routing (Gemini is already very good at this).

**What it would look like (future module):**
```python
# New MCP server exposes:
- search_tools(query: str, asker_context: dict) -> List[ToolSchema]
- explain_tool_choice(query: str, chosen_tool: str) -> str

# Agent would call:
relevant_tools = call_tool(session, "search_tools", 
                          {"query": text, "asker_context": {...}})
# Then only pass those tools to Gemini, reducing token usage
```

[Answer]: A

---

## Assumptions

1. **Staff ID pattern:** The pattern is exactly one letter (case-insensitive) followed by exactly 3 digits. This matches the test examples (E012, e012, E017, E013).

2. **Guard runs first:** `handler.py` already calls `guard.refusal_for()` before any agent work, so we just implement the detection logic.

3. **LangGraph basics:** The graph has 3 components: a model node, a tool node, and a routing function that decides "continue to tools", "continue to model", or "end".

4. **Tool results structure:** The agent returns `tool_results` as a list of dicts with `{"name": tool_name, "data": result}`, matching what `handler._add_citations()` expects.

5. **Steps order:** Steps are appended in the order work happens: AI call, then tool calls (possibly multiple), then next AI call, etc.

6. **No conversation memory:** Each message is standalone (the full build adds memory, but not in this module).

---

**Please fill in [Answer]: for each question above, then let me know you're done.**
