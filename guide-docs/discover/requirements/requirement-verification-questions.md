# Requirement Verification Questions: Module 3a

## Question 1: What should happen when an employee has no claims at all?

A. Return an empty JSON array `[]`  
B. Return an error message  
C. Return `null`  
D. Other (please describe)

**Recommended:** A  
**Why:** The test `test_an_unknown_employee_gets_no_claims` expects an empty list, and this is the most consistent API pattern.

[Answer]:A

---

## Question 2: How should the tool read the CSV file?

A. Read `data/expense_claims.csv` relative to the project folder  
B. Use an absolute path from an environment variable  
C. Use Path(__file__).parent to find the data folder  
D. Other (please describe)

**Recommended:** A  
**Why:** The pattern in the existing code uses PROJECT_FOLDER from mcp_runtime.py, and the server runs with `cwd=PROJECT_FOLDER`.

[Answer]:A

---

## Question 3: Should the tool verify that the asker exists in employees.csv?

A. No, just return empty list if no claims match  
B. Yes, and raise an error if the employee doesn't exist  
C. Yes, but return empty list if the employee doesn't exist  
D. Other (please describe)

**Recommended:** A  
**Why:** The test expects E999 (unknown employee) to get `[]`, not an error. Simpler and faster.

[Answer]:A

---

## Question 4: How should dates be formatted in the output?

A. As strings in YYYY-MM-DD format, exactly as they appear in the CSV  
B. As ISO 8601 timestamps with time  
C. As Unix timestamps  
D. Other (please describe)

**Recommended:** A  
**Why:** The task rules say "dates as YYYY-MM-DD" and the test checks `claim["expense_date"] == "2026-12-07"`.

[Answer]:A

---

## Question 5: What should the "newest first" sorting be based on?

A. Sort by `submitted_on` date, descending  
B. Sort by `expense_date`, descending  
C. Sort by `claim_id`, descending  
D. Other (please describe)

**Recommended:** A  
**Why:** "Submitted on" is when the claim entered the system, which is the most natural meaning of "newest". The test for E012 expects EXP-0031 before EXP-0027, and EXP-0031 was submitted on 2026-12-02 while EXP-0027 was submitted on 2026-11-21.

[Answer]:A

---

## Question 6: Should amounts stay as numbers or become strings?

A. Keep as numbers (integers or floats)  
B. Convert to strings  
C. Other (please describe)

**Recommended:** A  
**Why:** The description says "amounts in rupees" but doesn't say "as strings". JSON supports numbers natively, and that's more useful for the model and for any calculation.

[Answer]:A
