# Requirements: Module 4 - Deciding Claims in Code

## Goal

Implement `decide_claim()` in `claim_rules.py` as a pure Python function that applies three Finance rules to decide whether an expense claim is approved, refused, or needs manager review. This function must be unhackable by prompt injection because it never calls AI - it only examines the facts (amount, date, vendor) and applies fixed rules that code enforces.

## Functional Requirements

### FR1: FIN-001 Meal Limit by Grade
Check if the claim amount is at or under the meal limit for the employee's grade.
- **Input:** `claim["amount"]`, `claim["grade"]`, `rules["meal_limit"]` (dict mapping grade to limit)
- **Pass condition:** amount <= limit for that grade
- **If grade not in meal_limit or grade is ""**: go to manager_review (not clearly fine)
- **If passes:** record check with passed=True
- **If fails:** record check with passed=False, but continue checking other rules

### FR2: FIN-003 30-Day Deadline
Check if the expense is at most 30 days old (or whatever `rules["max_age_days"]` specifies).
- **Input:** `claim["expense_date"]` (string "YYYY-MM-DD"), `today` (date object), `rules["max_age_days"]`
- **Age calculation:** (today - expense_date).days
- **Pass condition:** age <= max_age_days (so 30 days passes, 31 fails)
- **Date comparison:** Parse expense_date to date, compare as dates not strings
- **If fails:** decision = "refused", decided_by = "FIN-003"

### FR3: FIN-008 Duplicate Detection
Check if an earlier claim has the same vendor and expense_date.
- **Input:** `earlier_claims` (list of dicts with "vendor" and "expense_date")
- **Duplicate definition:** Same vendor (ignoring case and extra spaces) AND same date
- **Vendor normalization:** `vendor.strip().lower()` with multiple spaces collapsed to single: `" ".join(vendor.split())`
- **Implementation:** Build a set of (normalized_vendor, date) pairs from earlier_claims once, then check if (normalize(claim["vendor"]), claim["expense_date"]) is in the set
- **If duplicate found:** decision = "refused", decided_by = "FIN-008" (this wins over FIN-003 if both fail)

### FR4: Decision Logic
Evaluate all three rules in order (FIN-001, FIN-003, FIN-008), record all checks, then decide:
- **If duplicate (FIN-008 fails):** "refused" with decided_by "FIN-008"
- **Else if late (FIN-003 fails):** "refused" with decided_by "FIN-003"
- **Else if over limit or no limit known (FIN-001 fails or grade not in meal_limit):** "manager_review" with decided_by ""
- **Else (all pass):** "approved" with decided_by "AUTO-001"

### FR5: Return Structure
Return a dict with:
- `decision`: "approved", "refused", or "manager_review"
- `decided_by`: "AUTO-001" (approved), "FIN-003" or "FIN-008" (refused), or "" (manager_review)
- `checks`: List of 3 dicts, one per rule, each with:
  - `rule_id`: "FIN-001", "FIN-003", or "FIN-008"
  - `name`: Human-readable rule name
  - `checked`: String describing what was compared (e.g., "₹2,600 against limit ₹2,500")
  - `passed`: Boolean

## Guardrails (enforced in code)

### GR1: Pure function - no external calls
`decide_claim()` is a pure function that receives all data as arguments. It makes:
- **No AI calls** (Gemini never sees the decision logic)
- **No file reads** (rule card and earlier claims are passed in)
- **No database queries** (claims_store is called by claim_decision.py, not by decide_claim)
- **No clock access** (today's date is passed as an argument)

This makes it:
- **Easy to test** (no mocks needed, just call it with test data)
- **Impossible to fool** (no prompt on a receipt can reach this code)
- **Auditable** (the logic is visible Python code, not hidden in AI weights)

### GR2: Safe default to manager review
Any situation not explicitly handled as "approved" or "refused" goes to manager_review:
- Grade not in meal_limit dict → manager_review (not approved)
- Amount exactly at limit → approved (but over limit → manager_review)
- Unknown edge case → manager_review

Code enforcement: if-elif-else chain with manager_review as the final else.

### GR3: Duplicate check is O(1) per claim
Build the set of (vendor, date) tuples once from earlier_claims, then each duplicate check is a single set membership test. With n earlier claims, checking m new claims is O(n + m), not O(n*m).

Code enforcement: `earlier_set = {(normalize(c["vendor"]), c["expense_date"]) for c in earlier_claims}` before the main logic, then `is_duplicate = (normalize(claim["vendor"]), claim["expense_date"]) in earlier_set`.

## How Each Requirement Will Be Tested

**FR1 (Meal limit):**
- `test_exactly_at_the_meal_limit_passes` → amount=2500, grade="3" (limit 2500) → approved
- `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval` → amount=2501 → manager_review
- `test_the_limit_depends_on_the_grade` → grade="1" limit 1500, grade="2" limit 2000
- `test_no_known_limit_for_the_grade_goes_to_the_manager` → grade="" → manager_review

**FR2 (Deadline):**
- `test_thirty_days_old_passes` → expense_date 30 days before today → approved
- `test_thirty_one_days_old_is_refused_by_fin_003` → 31 days → refused, FIN-003

**FR3 (Duplicates):**
- `test_a_duplicate_is_refused_by_fin_008` → "Cafe  Aroma " vs "CAFE AROMA", same date → refused, FIN-008
- `test_same_vendor_on_another_day_is_not_a_duplicate` → same vendor, different date → approved
- `test_a_duplicate_wins_over_the_deadline` → both duplicate and late → decided_by FIN-008

**FR4 (Decision logic):**
- `test_a_claim_that_passes_all_three_rules_is_approved` → all pass → approved, AUTO-001

**FR5 (Return structure):**
- `test_each_check_says_what_was_compared` → verify check["checked"] exists and check["passed"] is bool

**Integration:**
- `uv run pytest tests/test_module4.py` → all 12 tests pass
- `uv run pytest` → all earlier module tests still pass
- Manual: file RC-14.png, confirm it → "Approved automatically (AUTO-001)"
- `uv run check.py` → all checks pass

---

## Summary

We're building a decision function that code controls, not AI. The three rules (meal limit, deadline, duplicate) are checked in pure Python against facts from the claim. A receipt saying "pre-approved" on it doesn't matter because Gemini only reads the receipt - it never sees decide_claim(). The function is testable (pure, no I/O) and auditable (plain Python logic). Manager review is the safe default for anything unclear.
