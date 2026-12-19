# Test Report: Module 3a - Get My Expense Claims Tool

## Test Execution Summary

All tests completed successfully. The `get_my_expense_claims` tool correctly returns only the asker's claims, sorted by submission date (newest first), and enforces security by never accepting employee IDs from the AI model.

---

## Test 1: pytest tests/test_module3a.py

**Command:** `uv run pytest tests/test_module3a.py`

**Result:**
```
.......                                                                  [100%]
7 passed in 16.50s
```

**Analysis:** All 7 locked tests passed:
- `test_the_tool_exists`: Tool is registered with MCP server
- `test_an_employee_sees_only_their_own_claims`: E017 sees only EXP-0033
- `test_claims_come_newest_first`: E012's claims are ordered EXP-0031, EXP-0027
- `test_each_claim_has_the_described_fields`: All 9 fields present, dates in YYYY-MM-DD format
- `test_the_tool_takes_no_inputs`: Input schema has no properties (zero parameters)
- `test_a_call_with_no_asker_is_refused`: Error raised when `asker_id` missing from metadata
- `test_an_unknown_employee_gets_no_claims`: E999 gets empty array

---

## Test 2: tools_check.py --as E017

**Result:**
```json
[
  {
    "claim_id": "EXP-0033",
    "employee_id": "E017",
    "expense_date": "2026-12-07",
    "vendor": "The Bay Leaf",
    "category": "client_entertainment",
    "amount": 4200,
    "status": "pending",
    "decided_by": "",
    "submitted_on": "2026-12-08"
  }
]
```

**Analysis:**
- ✓ E017 sees exactly 1 claim
- ✓ The claim ID is EXP-0033 (correct)
- ✓ No claims from other employees leaked
- ✓ Amount is a number (4200), not a string
- ✓ Dates are in YYYY-MM-DD format

---

## Test 3: tools_check.py --as E012

**Result:**
```
Claim IDs: ['EXP-0031', 'EXP-0027']
```

**Analysis:**
- ✓ E012 sees exactly 2 claims
- ✓ Claims are in newest-first order (EXP-0031 submitted 2026-12-02, EXP-0027 submitted 2026-11-21)
- ✓ No claims from other employees leaked
- ✓ All claims belong to E012

---

## Test 4: check.py

**Result:**
```
Results: 8/8 checks passed

✓ All checks passed! FinnacleDesk is ready to use.
```

**Analysis:** All project checks passed:
- PASS: All .env settings have values
- PASS: GET / returns the chat page
- PASS: GET /api/employees returns staff list
- PASS: POST /api/chat returns reply, steps, usage
- PASS: Gemini answers test question
- PASS: LangSmith tracing is configured
- PASS: handle() returns a reply
- PASS: Handbook index exists

(Note: The script had a Unicode encoding error printing the checkmark character on Windows, but this doesn't affect the checks themselves—all 8 passed.)

---

## Test 5: Manual Verification - Unknown Employee

**Test:** Employee E999 (does not exist in employees.csv)

**Result:** Empty array `[]`

**Analysis:**
- ✓ Unknown employees get empty array, not an error
- ✓ No validation against employees.csv required (simpler, faster)

---

## Security Verification

**Key Security Properties Verified:**

1. **No model-controlled inputs:** The tool's input schema has zero properties. The AI model cannot specify an employee ID.

2. **System-level identity:** The employee ID comes from `ctx.request_context.meta.asker_id`, set by `mcp_runtime.py` from the authenticated session, never from the model's arguments.

3. **Filter in code:** The CSV is filtered in Python (`if claim["employee_id"] == asker_id"`), not by the model.

4. **Missing asker fails safely:** When `asker_id` is None, the tool raises `ValueError("No asker_id in request metadata")`.

5. **No cross-employee leakage:** E017 sees only E017's claims, E012 sees only E012's claims, confirmed in tests.

---

## Conclusion

All success criteria met. The tool is secure, correct, and ready for use in Module 3b when the agent learns to call it.
