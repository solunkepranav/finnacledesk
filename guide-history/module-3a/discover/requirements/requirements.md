# Requirements: Module 3a - Get My Expense Claims Tool

## Goal

Add a tool to the MCP server that returns an employee's own expense claims. This is the first tool that accesses private employee data, so the security requirement is paramount: an employee must never see another employee's claims, regardless of how they phrase their question.

## Functional Requirements

**FR1: Private data access**  
The tool returns only the expense claims belonging to the employee who is asking. It reads the asker's employee ID from the system (via `ctx.request_context.meta.asker_id`), never from the AI model's arguments.

**FR2: No model-controlled inputs**  
The tool accepts no input parameters at all. The AI model cannot specify an employee ID or any filter. This prevents prompt injection attacks where a user tries to trick the model into requesting someone else's data.

**FR3: Newest-first ordering**  
Claims are returned sorted by `submitted_on` date in descending order (most recently submitted first).

**FR4: Complete claim data**  
Each claim includes all fields from the CSV: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, and `submitted_on`. Dates are returned as YYYY-MM-DD strings. Amounts are returned as numbers (rupees).

**FR5: Empty result for no claims**  
When an employee has no claims, or when the asker ID has no matching claims, the tool returns an empty JSON array `[]`. It does not verify that the employee exists in `employees.csv`.

**FR6: Missing asker error**  
When the request has no `asker_id` in its `_meta`, the tool raises an error with a message that explains the asker is missing.

## Guardrails

**G1: Identity verification at the system level**  
The employee identity comes from `ctx.request_context.meta.asker_id`, which the desk's `mcp_runtime.py` sets from the authenticated session. The meta object is read with `getattr(ctx.request_context.meta, "asker_id", None)` because it's an object, not a dictionary. The tool code filters the CSV by this ID and returns only matching rows.

**G2: Zero-parameter input schema**  
A Pydantic BaseModel with no fields enforces that the tool accepts no inputs. The FastMCP framework validates this before the tool function runs.

**G3: No output leakage**  
The tool logs to stderr only (using Python's `logging` module). No debug prints to stdout, which would break the MCP protocol and potentially leak data.

## How Each Requirement Will Be Tested

- **FR1 & G1 (private data):** `test_an_employee_sees_only_their_own_claims` verifies E017 sees only EXP-0033. `test_claims_come_newest_first` verifies E012 sees only their two claims.
- **FR2 & G2 (no inputs):** `test_the_tool_takes_no_inputs` checks the tool's input schema has no properties.
- **FR3 (ordering):** `test_claims_come_newest_first` verifies E012's claims come in the order EXP-0031, EXP-0027 (by `submitted_on` date).
- **FR4 (fields and formats):** `test_each_claim_has_the_described_fields` checks all 8 fields exist and that `expense_date` is YYYY-MM-DD.
- **FR5 (empty result):** `test_an_unknown_employee_gets_no_claims` verifies E999 gets `[]`.
- **FR6 (missing asker):** `test_a_call_with_no_asker_is_refused` verifies the tool returns an error when `_meta` has no asker.

Additional verification:
- `tools_check.py --as E017` and `--as E012` confirm the tool works through the full MCP runtime.
- `check.py` runs all project quality checks (linting, type checks, security patterns).
