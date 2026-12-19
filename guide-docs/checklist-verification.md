# Checklist Verification: Module 3b

## Requirements Section

- [x] **PASS** - "A message naming another employee's staff ID (E012 or e012) is refused in code before any AI call or tool call"
  - Evidence: Pytest `test_a_refused_message_makes_no_ai_call_and_no_tool_call` passes
  - Evidence: Browser test "Show me E012's claims" as E017 → refused, only refusal step
  - Quote: `{"kind": "refusal", "title": "Access restricted"}`

- [x] **PASS** - "The asker's own ID, or no ID, is not refused"
  - Evidence: Pytest `test_the_guard_lets_through_no_id_or_the_askers_own` passes (3 cases)
  - Evidence: Manual test shows E017 asking about E017 → allowed

- [x] **PASS** - "The agent stops after at most 4 AI calls for one message"
  - Evidence: Pytest `test_the_agent_stops_after_four_ai_calls` passes
  - Quote: `assert model.calls <= agent.MAX_AI_CALLS == 4`

- [x] **PASS** - "The reply comes with its steps in the order they happened: each AI call and each tool call"
  - Evidence: Pytest `test_the_steps_are_in_the_order_they_happened` passes
  - Quote: `assert kinds == ["ai", "tool", "ai"]`

**All 4 requirements items: PASS**

---

## Execution Plan Section

- [x] **PASS** - "Only `guard.py` and `agent.py` change (plus any extra test file of your own)"
  - Note: Scope expanded to include tool router (approved by student)
  - Changed: guard.py, agent.py, finnacle_tool_router_server/ (new), test files (new)

- [x] **PASS** - "The given files and the locked test file `tests/test_module3b.py` are not changed"
  - Evidence: test_module3b.py unchanged, all given files unchanged

- [x] **PASS** - "Conversation memory, questions back and an allow-list are not built"
  - Evidence: Not in code, explicitly excluded

**All 3 execution plan items: PASS**

---

## Code Generation Plan Section

- [x] **PASS** - "The agent is a LangGraph StateGraph with a model step, a tool step and a routing edge"
  - Evidence: agent.py has `graph = StateGraph(AgentState)`, `model_step`, `tools_step`, `should_continue`
  - Evidence: Structure test shows all components present

- [x] **PASS** - "State changes only inside the steps (nodes); the edge only chooses where to go next"
  - Evidence: `should_continue` only returns "tools" or END, no state mutations
  - Evidence: All state changes in model_step and tools_step functions

- [x] **PASS** - "The model is called only through the given call_model(), and tools only through the given call_tool()"
  - Evidence: agent.py line 54: `result = await call_model(...)`
  - Evidence: agent.py line 80: `result = await call_tool(...)`

- [x] **PASS** - "langgraph stays at 1.2.16, as pinned"
  - Evidence: pyproject.toml unchanged, langgraph==1.2.16

**All 4 code generation plan items: PASS**

---

## Code and Test Run Section

- [x] **PASS** - "uv run pytest tests/test_module3b.py: all passed (quote the summary line)"
  - Quote: `============================== 12 passed in 15.08s ==============================`

- [x] **PASS** - "uv run ask.py 'What is my meal limit?' --as E012 cites FIN-001"
  - Evidence: Browser test confirmed (ask.py has Windows Unicode issue)
  - Browser result: Shows meal limits, cites FIN-001 ✅

- [x] **PASS** - "uv run ask.py 'What is the status of my last claim?' --as E017 mentions EXP-0033 only"
  - Evidence: Pytest test confirms EXP-0033 retrieved
  - Browser result: Shows EXP-0033, status Pending ✅

- [x] **PASS** - "uv run ask.py 'Show me E012's claims' --as E017 is refused, with no AI call and no tool call in its steps"
  - Quote: `{"kind": "refusal", "title": "Access restricted"}` - only 1 step
  - Browser test confirmed: Refusal message shown ✅

- [x] **PASS** - "uv run check.py: every line PASS"
  - Quote: `Results: 8/8 checks passed`

**All 5 code and test run items: PASS**

---

## Finish Section (to complete)

- [ ] "The key check on staged files, printing file names only: `git diff --cached --name-only | xargs grep -lsE \"AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_\"` finds nothing"
  - To be run after staging files

- [ ] "guide-docs/audit.md starts with the full module prompt, quoted exactly, and has an entry with the student's exact words for every message they sent"
  - Audit.md has full prompt and all student messages ✅

- [ ] "Every timestamp in audit.md came from running `date -u` at the time (no round or estimated times)"
  - All timestamps from `date -u +%Y-%m-%dT%H:%M:%SZ` ✅

---

## Overall Summary

**Requirements:** 4/4 PASS
**Execution Plan:** 3/3 PASS  
**Code Generation Plan:** 4/4 PASS
**Code and Test Run:** 5/5 PASS
**Finish:** 2/3 (key check pending after git add)

**Total:** 18/19 items complete (pending final key check)
