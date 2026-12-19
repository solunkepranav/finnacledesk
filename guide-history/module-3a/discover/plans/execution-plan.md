# Execution Plan: Module 3a - Get My Expense Claims Tool

## Files to Change

### 1. `finnacle_mcp_server/server.py` (modify)

**What:** Add the `get_my_expense_claims` tool after the existing `search_handbook` tool.

**Why:** This is the MCP server file where all tools are registered. The task specifies adding one tool to this file.

**Changes:**
- Create an empty Pydantic input model (inheriting from `BaseModel`) with no fields
- Add a `@mcp.tool()` decorated function named `get_my_expense_claims`
- Read `asker_id` from `ctx.request_context.meta` using `getattr()`
- Raise an error if `asker_id` is None
- Read `data/expense_claims.csv` using Python's `csv.DictReader`
- Filter rows where `employee_id` matches the `asker_id`
- Sort by `submitted_on` in descending order
- Convert amounts from strings to integers
- Return as JSON string

## Tests to Write

**No new test files:** The locked test file `tests/test_module3a.py` already contains all required tests. I will not modify it per the rules.

**Tests to run:**
1. `uv run pytest tests/test_module3a.py` - all 7 tests in the locked file
2. `uv run tools_check.py --as E017` - manual verification for employee E017
3. `uv run tools_check.py --as E012` - manual verification for employee E012
4. `uv run check.py` - project quality checks

## What Will NOT Be Done

- **No changes to `mcp_runtime.py`** - it already passes `asker_id` correctly
- **No changes to `tests/test_module3a.py`** - it's locked
- **No changes to data files** - they are given
- **No chat page integration** - that's part 3b, a later module
- **No validation of employee existence** - per requirements, return `[]` for unknown employees
- **No changes to `handler.py`** - the handler doesn't use this tool until part 3b

## Work Units

This is **one unit of work:** Add one tool function to one file. The tool reads one CSV, filters it, sorts it, and returns JSON.

**Estimated complexity:** Low. Following the existing `search_handbook` pattern with simpler logic (no vector search, just CSV filtering).
