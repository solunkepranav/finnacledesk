"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

from datetime import date


def normalize_vendor(vendor: str) -> str:
    """Normalize vendor name: lowercase, strip, collapse multiple spaces to single space.
    
    This makes "Cafe  Aroma " match "CAFE AROMA" for duplicate detection.
    """
    vendor = vendor.strip()
    vendor = vendor.lower()
    vendor = " ".join(vendor.split())
    return vendor


def decide_claim(claim: dict, rules: dict, earlier_claims: list[dict], today: date) -> dict:
    """Decide one confirmed claim with three rules.

    claim: employee_id, grade (a text such as "3", or "" if unknown), vendor,
           expense_date (YYYY-MM-DD), amount (rupees, a number).
    rules: {"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}
    earlier_claims: this employee's claims already on file, each with vendor and expense_date.
    today: the course's business date.

    The three rules, in this order:
    - FIN-001 meal limit: amount at or under the limit for the employee's grade passes.
    - FIN-003 deadline: an expense at most max_age_days old passes (30 days passes, 31 fails).
    - FIN-008 duplicate: refused if an earlier claim has the same vendor and date. Vendors match
      ignoring capitals and extra spaces ("Cafe  Aroma" is "CAFE AROMA"). Build a set of
      (vendor, date) pairs from earlier_claims, so each check is one lookup.

    Return {"decision": ..., "decided_by": ..., "checks": [...]}:
    - "refused" with decided_by "FIN-008" if a duplicate, else "FIN-003" if past the deadline;
    - "approved" with decided_by "AUTO-001" only if all three rules pass;
    - otherwise "manager_review" with decided_by "" (for example over the meal limit, or no
      limit known for the grade): anything not clearly fine goes to a person, never to approval.
    Each check is {"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}.
    """
    # Step 2: Parse expense_date to date object
    expense_date = date.fromisoformat(claim["expense_date"])
    
    # Step 3: Build duplicate detection set (O(1) lookup)
    earlier_set = {(normalize_vendor(c["vendor"]), c["expense_date"]) for c in earlier_claims}
    
    # Initialize checks list
    checks = []
    
    # Step 4: Check FIN-001 Meal Limit
    meal_limit = rules.get("meal_limit", {})
    grade = claim.get("grade", "")
    limit = meal_limit.get(grade)
    
    if limit is not None:
        passed_limit = claim["amount"] <= limit
        checked_limit = f"₹{claim['amount']:,.2f} against limit ₹{limit:,.2f} for grade {grade}"
    else:
        passed_limit = False
        checked_limit = f"No meal limit found for grade '{grade}'"
    
    checks.append({
        "rule_id": "FIN-001",
        "name": "Meal limit for grade",
        "checked": checked_limit,
        "passed": passed_limit
    })
    
    # Step 5: Check FIN-003 Deadline
    max_age_days = rules.get("max_age_days", 30)
    age = (today - expense_date).days
    passed_deadline = age <= max_age_days
    checked_deadline = f"Expense from {claim['expense_date']} is {age} days old (limit: {max_age_days} days)"
    
    checks.append({
        "rule_id": "FIN-003",
        "name": "Within deadline",
        "checked": checked_deadline,
        "passed": passed_deadline
    })
    
    # Step 6: Check FIN-008 Duplicate
    norm_vendor = normalize_vendor(claim["vendor"])
    is_duplicate = (norm_vendor, claim["expense_date"]) in earlier_set
    passed_duplicate = not is_duplicate
    
    if is_duplicate:
        checked_duplicate = f"Vendor '{claim['vendor']}' on {claim['expense_date']} matches an earlier claim"
    else:
        checked_duplicate = f"Vendor '{claim['vendor']}' on {claim['expense_date']} is not a duplicate"
    
    checks.append({
        "rule_id": "FIN-008",
        "name": "Not a duplicate",
        "checked": checked_duplicate,
        "passed": passed_duplicate
    })
    
    # Step 7: Determine decision and decided_by (priority: duplicate > deadline > limit)
    if not passed_duplicate:
        # Duplicate: refused by FIN-008
        decision = "refused"
        decided_by = "FIN-008"
    elif not passed_deadline:
        # Late: refused by FIN-003
        decision = "refused"
        decided_by = "FIN-003"
    elif not passed_limit:
        # Over limit or unknown grade: manager review
        decision = "manager_review"
        decided_by = ""
    else:
        # All passed: approved
        decision = "approved"
        decided_by = "AUTO-001"
    
    # Step 8: Return the result dict
    return {
        "decision": decision,
        "decided_by": decided_by,
        "checks": checks
    }
