# Requirements Verification Questions: Module 4

## Questions

### 1. Date comparison precision
When checking the 30-day deadline, should we:

**Options:**
- A. Compare dates only (expense_date vs today), ignoring time of day
- B. Consider it passed if expense_date is exactly 30 days before today (inclusive)
- C. Consider it passed if the age is <= 30 days (so 30 passes, 31 fails)
- D. Other (please describe)

**Recommended:** C
**Why:** The docstring says "at most max_age_days old passes (30 days passes, 31 fails)" which means age <= 30 is the boundary.

[Answer]:

---

### 2. Vendor normalization details
When comparing vendors for duplicates, "ignoring capitals and extra spaces" means:

**Options:**
- A. Convert to lowercase, then collapse multiple spaces to single spaces, strip leading/trailing
- B. Convert to uppercase, remove ALL spaces completely
- C. Case-insensitive comparison only, preserve spaces
- D. Other (please describe)

**Recommended:** A
**Why:** "Cafe  Aroma" becoming "cafe aroma" is natural normalization. Uppercase works too, but lowercase is conventional. The test shows "Cafe  Aroma " (trailing space) matching "CAFE AROMA".

[Answer]:

---

### 3. Meal limit check for exact match
When a claim amount exactly equals the meal limit for the grade:

**Options:**
- A. It passes (approved if other checks pass)
- B. It goes to manager review (not "clearly fine")
- C. Other (please describe)

**Recommended:** A
**Why:** The test `test_exactly_at_the_meal_limit_passes` explicitly checks that amount=2500 (the grade 3 limit) is approved. "At or under" means <=.

[Answer]:

---

### 4. Missing or unknown grade handling
When the employee's grade is an empty string or not in the meal_limit dict:

**Options:**
- A. Go to manager_review with decided_by ""
- B. Refuse with decided_by "FIN-001"
- C. Skip the FIN-001 check and continue to other rules
- D. Other (please describe)

**Recommended:** A
**Why:** The docstring says "anything not clearly fine goes to 'manager_review'" and the test `test_no_known_limit_for_the_grade_goes_to_the_manager` confirms this.

[Answer]:

---

### 5. Rule evaluation order and short-circuiting
If a claim fails multiple rules (e.g., both duplicate and over limit):

**Options:**
- A. Evaluate all three rules, record all checks, return the first failure
- B. Stop at the first failed rule, don't evaluate the rest
- C. Evaluate all rules, return whichever failure is "worse"
- D. Other (please describe)

**Recommended:** A
**Why:** The return value includes "checks": [...] with all three checks. The test `test_a_duplicate_wins_over_the_deadline` shows FIN-008 is returned when both fail, implying rule order matters but all are checked.

[Answer]:

---

### 6. The "checks" array structure
Each check dict should contain:

**Options:**
- A. rule_id, name, checked (string describing what was compared), passed (boolean)
- B. rule_id, name, passed only
- C. rule_id, checked, passed (no name)
- D. Other (please describe)

**Recommended:** A
**Why:** The docstring explicitly says "Each check is {rule_id, name, checked, passed}" and the test `test_each_check_says_what_was_compared` verifies check["checked"] exists and check["passed"] is a bool.

[Answer]:

---

## Assumptions

1. **Date parsing:** The expense_date in the claim dict is already a string in "YYYY-MM-DD" format, which we parse to date using `date.fromisoformat()`.

2. **Rule order matters:** We check FIN-001 (meal limit), then FIN-003 (deadline), then FIN-008 (duplicate), but we record all three checks regardless of outcomes. The decided_by field uses the FIRST rule that causes a problem (or AUTO-001 if all pass).

3. **Duplicate check specifics:** We build the set once at the start: `{(normalize(c["vendor"]), c["expense_date"]) for c in earlier_claims}`. The normalization is: `vendor.strip().lower()` with multiple spaces collapsed to single spaces using `" ".join(vendor.split())`.

4. **Manager review is the safe default:** If amount > limit, or grade not in meal_limit dict, or any unexpected situation → manager_review with decided_by "". Only a claim that clearly passes all three rules gets "approved" with decided_by "AUTO-001".

5. **Refused vs manager_review priority:** A duplicate (FIN-008) or late claim (FIN-003) is "refused" with the specific decided_by. An over-limit or unknown-grade claim goes to "manager_review". The duplicate test shows FIN-008 wins over FIN-003 when both apply, so duplicates are checked last but have priority in decided_by.

6. **Pure function contract:** No external calls. The function receives rules dict with meal_limit and max_age_days, the today date, earlier_claims list, and the claim dict. Everything needed is in the arguments.

---

**Please fill in [Answer]: for each question above, then let me know you're done.**
