# Execution Plan: Module 4

## Files to Change (in order)

### 1. `claim_rules.py`
**What:** Implement `decide_claim()` function
**Why only this file:** The given code (claim_decision.py, receipt_reader.py, etc.) already handles reading receipts, gathering data, and calling decide_claim(). We fill in the decision logic only.
**Changes:**
- Remove the `raise NotImplementedError` line
- Add helper function `normalize_vendor(vendor: str) -> str` to handle lowercase + space collapsing
- Build the duplicate detection set from earlier_claims
- Parse expense_date string to date object
- Check FIN-001: meal limit for grade
- Check FIN-003: age <= max_age_days
- Check FIN-008: duplicate lookup in set
- Build checks list with all three checks
- Determine decision and decided_by based on which rules failed
- Return the dict with decision, decided_by, checks

## Tests to Write

**No new test files needed** - all tests exist in `tests/test_module4.py` (12 locked tests). These tests call decide_claim() directly with test data, so they verify the function works without needing the full claim flow.

**Existing tests verify:**
- Meal limit: at limit passes, over limit → manager, grade-specific limits, unknown grade → manager
- Deadline: 30 days passes, 31 days refused
- Duplicates: same vendor+date refused, different date passes, case-insensitive vendor matching
- Decision logic: all pass → approved, duplicate wins over deadline
- Return structure: checks have rule_id, name, checked, passed

## What We Will NOT Do

1. **Change the given files:** claim_decision.py, receipt_reader.py, receipt_flow.py, claims_store.py, handler.py stay unchanged
2. **Change the locked tests:** tests/test_module4.py stays unchanged
3. **Add AUTO-001 checks:** claim_decision.py (given) adds those (category=meal, no order text, under auto limit). We only implement the three Finance rules.
4. **Read the rule card file:** claim_decision.py loads it and passes rules dict to us
5. **Query the database:** claim_decision.py calls claims_store and passes earlier_claims list to us
6. **Call the AI:** Gemini reads receipts in receipt_reader.py (given), never in decide_claim()
7. **Add a claims approval UI:** Module 5 adds that; this module only decides
8. **Add logging or analytics:** Keep the function pure (no side effects)

## Verification Steps

After implementing `decide_claim()`:

1. **Run module tests:**
   ```
   uv run pytest tests/test_module4.py -v
   ```
   Expected: All 12 tests pass

2. **Run all tests (earlier modules):**
   ```
   uv run pytest
   ```
   Expected: All tests pass (including Module 1, 2, 3a, 3b tests)

3. **Manual receipt test:**
   ```
   uv run ask.py --receipt receipts/RC-14.png --as E012
   ```
   Then:
   ```
   uv run ask.py "Yes, file it" --as E012
   ```
   Expected: Reply contains "Approved automatically (AUTO-001)"

4. **System checks:**
   ```
   uv run check.py
   ```
   Expected: All lines PASS

## Order Summary

1. Implement `decide_claim()` in claim_rules.py
2. Run tests/test_module4.py (verify the function logic)
3. Run all tests (verify no regression)
4. Manual test with RC-14 receipt (verify integration)
5. Run check.py (verify system health)

This is a single-file, single-function module focused on one clear task: deciding claims based on three rules in pure Python code.
