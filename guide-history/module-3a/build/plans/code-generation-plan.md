# Code Generation Plan: Module 3a - Get My Expense Claims Tool

## Implementation Steps

### Step 1: Create the empty input model
- [x] Add a Pydantic `BaseModel` class named `GetMyExpenseClaimsInput` after the `SearchHandbookInput` class
- [x] Leave the class body empty (just `pass`) so it accepts no fields
- [x] Add a docstring: "Empty input model: this tool takes no parameters."

**Why:** The Pydantic model enforces at the framework level that the tool cannot accept any parameters. This prevents the AI model from trying to specify an employee ID.

---

### Step 2: Create the tool function signature
- [x] Add the `@mcp.tool()` decorator
- [x] Define function `get_my_expense_claims(ctx: Context) -> str:`
- [x] Add no other parameters besides `ctx`

**Why:** FastMCP registers functions with the `@mcp.tool()` decorator. The function takes only `ctx` (the request context) and returns a JSON string.

---

### Step 3: Write the tool's docstring for the AI model
- [x] Write a multi-line docstring that describes:
  - What the tool returns: "Get the expense claims of the employee who is asking"
  - That it takes no input
  - The output format: JSON array of claim objects, newest first
  - Each field and its format: `claim_id` (string), `employee_id` (string), `expense_date` (YYYY-MM-DD), `vendor` (string), `category` (string), `amount` (rupees as number), `status` (string), `decided_by` (string or empty), `submitted_on` (YYYY-MM-DD)

**Why:** The AI model reads this docstring to understand when and how to use the tool. Clear field descriptions help the model interpret the results correctly.

---

### Step 4: Read and validate the asker ID
- [x] Call `asker_id = asker_id_from(ctx)` to get who is asking
- [x] Check if `asker_id is None`
- [x] If None, raise `ValueError("No asker_id in request metadata")`
- [x] Log to stderr: `logger.info("get_my_expense_claims called by %s", asker_id)`

**Why:** The asker ID comes from the system, not the model. If it's missing, the request is malformed and must fail immediately with a clear error message. Logging to stderr helps debug without breaking the MCP protocol.

---

### Step 5: Read and parse the CSV file
- [x] Import `csv` at the top of the file
- [x] Open `"data/expense_claims.csv"` with `open()` in read mode with `encoding="utf-8"`
- [x] Use `csv.DictReader(file)` to parse it
- [x] Read all rows into a list

**Why:** The MCP server runs with `cwd=PROJECT_FOLDER`, so the relative path works. `DictReader` gives us each row as a dictionary with field names from the header. We read all rows because we need to filter and sort them.

---

### Step 6: Filter claims for the asker
- [x] Filter the list to keep only rows where `row["employee_id"] == asker_id`

**Why:** This is the core security requirement: return only the asker's claims. The filter happens in Python code, not in the model's arguments.

---

### Step 7: Sort claims newest first
- [x] Sort the filtered list by `row["submitted_on"]` in descending order
- [x] Use `sorted(claims, key=lambda c: c["submitted_on"], reverse=True)`

**Why:** The requirements specify "newest first" means most recently submitted. The CSV dates are YYYY-MM-DD strings, which sort correctly as strings.

---

### Step 8: Convert amounts to numbers
- [x] For each claim in the sorted list, convert `claim["amount"]` from string to `int()`
- [x] Use a list comprehension or loop to build the final list

**Why:** The CSV stores amounts as strings, but JSON should return them as numbers for the model to use in calculations. The test expects numeric amounts.

---

### Step 9: Return as JSON
- [x] Use `json.dumps(claims, ensure_ascii=False)` to serialize the list
- [x] Return the JSON string

**Why:** MCP tools return strings. The `ensure_ascii=False` matches the existing `search_handbook` pattern and handles Unicode vendor names correctly.

---

### Step 10: Run all tests
- [x] Run `uv run pytest tests/test_module3a.py` and verify all 7 tests pass
- [x] Run `uv run tools_check.py --as E017` and verify it shows only EXP-0033
- [x] Run `uv run tools_check.py --as E012` and verify it shows EXP-0031 and EXP-0027 in that order
- [x] Run `uv run check.py` and verify every check passes

**Why:** These are the success criteria. All must pass before the module is complete.
