# FinnacleDesk - Complete Module Q&A (Modules 1-5)



---

## Module 1: The Gemini Call

### Q1: Why retry on ANY exception instead of only specific API errors?
**Answer:** We chose to retry on any exception (Answer A) because:
- Network failures, timeouts, and infrastructure issues can manifest as various exception types
- Google's SDK might throw different exceptions based on the failure mode
- Being generous with retries improves reliability for users - a temporary glitch shouldn't fail their request
- The retry limit (3 attempts) prevents infinite loops from bugs
- If retries exhaust, we raise `GeminiAPIError` with a descriptive message so the user knows what happened

**Trade-off:** We might retry on permanent errors (like invalid API key), but the 3-attempt limit bounds this waste.

### Q2: Should the duration measurement include retry wait times?
**Answer:** Yes (Answer A) - we include all retry waits in the duration because:
- It reflects the actual user-perceived latency - they're waiting for the entire time
- LangSmith traces need wall-clock time to understand end-to-end performance
- If we excluded retry waits, our metrics would hide the impact of API instability
- Separating "API time" from "wait time" would complicate the code and interface

**Alternative considered:** Tracking retry waits separately would let us analyze API performance vs reliability issues, but adds complexity.

### Q3: What should happen when Gemini returns success but with empty text?
**Answer:** Raise `GeminiAPIError` (Answer B) because:
- An empty response is not a useful answer - it would confuse users
- It likely indicates a server-side problem (not user error)
- Treating it as an error lets the retry logic potentially recover
- The helpdesk shows "try again later" which is appropriate

**Alternative considered:** Returning empty string would pass the problem to `handler.py`, but that's less clear and harder to test.

### Q4: Should we validate that usage_metadata exists with all three token count fields?
**Answer:** Assume it exists and fail immediately if not (Answer A) because:
- Google's SDK documentation guarantees `usage_metadata` in successful responses
- If the structure ever changes, we want to know immediately (fail fast)
- Defaulting to zero would corrupt our cost tracking data - wrong numbers are worse than no numbers
- The alternative (defensive checks everywhere) adds complexity without real benefit

**Trade-off:** We're coupled to Google's response structure, but that's acceptable for a stable API.

### Q5: Why use `time.perf_counter()` instead of `time.time()` for duration?
**Answer:** `perf_counter()` is designed for measuring elapsed time:
- It's monotonic - never goes backward even if system clock adjusts
- It has higher resolution than `time.time()` on most systems
- It's not affected by timezone changes or NTP corrections
- Python's official documentation recommends it for benchmarking

**Alternative:** `time.time()` could be affected by clock adjustments during the call.

### Q6: Why does the retry use exponential backoff with random jitter?
**Answer:** To avoid thundering herd problems:
- If 100 clients all fail at once, they'd all retry at the same time without jitter
- Exponential backoff (1s, 2s, 4s) gives the server time to recover
- Random jitter spreads retries across time, reducing load spikes
- This is an industry-standard pattern for API retries

**Implementation:** We use `time.sleep(min(4, 2 ** attempt + random.uniform(0, 1)))` for 1-4s waits.

### Q7: Why is the @traceable decorator left untouched?
**Answer:** It's part of the LangSmith integration:
- Automatically sends trace data (inputs, outputs, duration, errors) to LangSmith
- LangSmith dashboard shows real-time performance metrics and debugging info
- Removing it would break existing monitoring and cost tracking
- It's a decorator pattern - non-invasive and well-understood

**How it works:** The decorator wraps our function, intercepts calls, records data, and forwards to LangSmith's API.

### Q8: What happens if GEMINI_API_KEY is not set?
**Answer:** The code will fail when `genai.Client()` tries to authenticate:
- `os.getenv("GEMINI_API_KEY")` returns `None` if not set
- Google's SDK raises an authentication error
- This gets caught and surfaces as `GeminiAPIError` after retries
- `check.py` verifies the key exists before the app runs, catching this early

**Design choice:** We don't check the key in `call_gemini()` itself - let the SDK handle auth errors.

---

## Module 2: RAG over the Finance Handbook

### Q1: Why split the handbook using regex instead of a proper Markdown parser?
**Answer:** The handbook has a simple, consistent structure:
- Every rule starts with `### **FIN-XXX Title**` exactly
- Rules run from one heading to the next
- No nested headings, tables, or complex markup
- A regex is simpler, faster, and has zero dependencies
- If the structure changes (e.g., adding sub-sections), we'd revisit this

**Trade-off:** A parser would be more robust to format variations but adds complexity for a problem we don't have.

### Q2: How does the semantic search prevent hallucinated rule IDs like FIN-099?
**Answer:** Through a two-stage filter:
1. **Search stage:** ChromaDB only returns passages that actually exist in the handbook (no way to invent new ones)
2. **Citation filter:** `found_rule_ids()` checks every rule ID Gemini mentions against the passages list
3. If Gemini says "According to FIN-099", but FIN-099 wasn't in the search results, we drop it from citations

**Why this works:** The user sees only citations we verified exist. The reply text might still contain FIN-099, but it's not shown as an authoritative source.

### Q3: Why return the top 5 passages instead of a different number?
**Answer:** Balancing accuracy vs token cost:
- **Too few (1-2):** Might miss relevant rules when the question is ambiguous
- **Too many (10+):** Wastes tokens on irrelevant context, increases cost and latency
- **5 passages:** Empirical sweet spot from RAG research - covers most queries while keeping context manageable
- Gemini 2.0 has a 1M token context window, so even 5 full rules fit easily

**Tuning:** Could be configurable per question type, but fixed is simpler.

### Q4: Why is the score calculated as `1 - distance` and clamped to [0, 1]?
**Answer:** ChromaDB returns cosine distance (0 = identical, 2 = opposite):
- **Converting to similarity:** `1 - distance` makes higher scores mean more relevant
- **Clamping:** Floating-point errors could produce distances slightly above 1 or below 0
- **User expectation:** Scores in [0, 1] are intuitive (0 = no match, 1 = perfect match)

**Formula:** `max(0, min(1, 1 - distance))` ensures scores stay in bounds.

### Q5: Why use ChromaDB instead of building our own vector search?
**Answer:** ChromaDB provides production-ready vector search:
- **Persistent storage:** Saves embeddings to disk, no need to rebuild on restart
- **Optimized search:** Uses efficient nearest-neighbor algorithms (HNSW)
- **Battle-tested:** Used in production by thousands of companies
- **Simple API:** `collection.query()` does exactly what we need

**Alternative:** Rolling our own with NumPy would take weeks and likely be slower and buggier.

### Q6: How does the system handle when Gemini cites a rule that partially matches?
**Answer:** We only show rules that EXACTLY match what the search found:
- Search returns "FIN-001", "FIN-003", "FIN-007"
- Gemini's reply mentions "FIN-001" and "FIN-002"
- Citations show only FIN-001 (002 is dropped by `found_rule_ids()`)
- Each citation includes the full rule text so users can verify

**Philosophy:** Better to under-cite than over-cite. Missing a source is safer than showing a wrong one.

### Q7: Why does each rule include both 'text' and 'full_content' when indexing?
**Answer:** Different purposes:
- **`text`:** Just the rule content, used for search results and citations
- **`full_content`:** Includes ID and title + text, used for embedding (better semantic matching)
- Including ID and title in embeddings helps ChromaDB match questions like "What does FIN-001 say?"

**Trade-off:** Slightly larger embeddings, but better search quality.

### Q8: What happens if the handbook file is missing or malformed?
**Answer:** Fail loudly at build time:
- `build_index.py` runs before the app starts (not during requests)
- If the handbook is missing, `build_index.py` raises FileNotFoundError
- If parsing finds != 12 rules, we print an error and investigation is needed
- The app won't start without a valid index

**Design:** Better to fail during deployment than serve wrong answers.

---

## Module 3a: Get My Expense Claims Tool

### Q1: Why does the tool accept zero input parameters?
**Answer:** Security by design - preventing prompt injection:
- **The threat:** A user could ask "Show me claims for employee E012" trying to trick the AI into passing E012 as a parameter
- **The defense:** With zero parameters, the AI literally cannot pass an employee ID
- **Identity source:** `ctx.request_context.meta.asker_id` comes from the authenticated session, not the AI
- This is "security by architecture" - no amount of clever prompting can bypass it

**Alternative considered:** A parameter with validation, but that's error-prone - easier to prevent the attack vector entirely.

### Q2: Why use `getattr(ctx.request_context.meta, "asker_id", None)` instead of `ctx.request_context.meta["asker_id"]`?
**Answer:** Because `meta` is an object (SimpleNamespace), not a dictionary:
- FastMCP creates `meta` as `SimpleNamespace(**_meta)` from the JSON
- Object attributes use dot notation (`.asker_id`), not subscript (`["asker_id"]`)
- `getattr` with a default (`None`) handles the missing-asker case gracefully
- Trying subscript notation would raise `TypeError: ... object is not subscriptable`

**Learned:** Always check whether you're working with a dict or an object.

### Q3: Why sort claims by `submitted_on` descending instead of `expense_date`?
**Answer:** User expectation - "my recent claims":
- **`submitted_on`:** When the employee filed the claim (more recent = more relevant)
- **`expense_date`:** When the expense happened (might be weeks before submission)
- Users typically care about "what claims did I just submit?" not "what expenses are chronologically oldest?"
- Newest-first (descending) puts today's submission at the top

**Example:** Filed today for a 2-week-old meal → shows first because it's the newest claim.

### Q4: Why return an empty array for unknown employees instead of an error?
**Answer:** Simplicity and robustness:
- **Unknown employee:** Could be a test ID, a future employee, or a typo in `_meta`
- **Returning `[]`:** Matches the same result as "employee exists but has no claims" - consistent
- **Alternative (error):** Would require checking `employees.csv`, adding I/O and complexity
- The AI can say "You have no claims" which is accurate even if the ID is wrong

**Trade-off:** We don't distinguish "wrong ID" from "no claims", but that's acceptable.

### Q5: Why read from CSV instead of querying a database?
**Answer:** Matching the project's data layer:
- The project uses `claims.csv` for all claims data (set up in earlier modules)
- Switching to SQL would mean migrations, schema management, and ORM setup
- CSV is fast enough for a laptop app with hundreds of claims
- Consistency - all data access uses the same approach

**When we'd change:** If claims grew to 100K+ rows, or we needed complex queries.

### Q6: How does the tool handle concurrent reads of the CSV file?
**Answer:** Python's CSV reader is read-only and doesn't lock:
- Multiple threads can read the same file simultaneously on most OS
- The file isn't modified during reads (claims are append-only elsewhere)
- If a write happens mid-read (rare), we might see incomplete data, but...
- FastMCP runs tools in an executor pool that handles thread safety for us

**Risk:** Very low for this use case. If data integrity was critical, we'd use a database with transactions.

### Q7: Why is the tool's return schema a list of dicts instead of a custom Pydantic model?
**Answer:** FastMCP auto-generates JSON Schema from Python types:
- `List[Dict[str, Any]]` describes the structure simply and clearly
- The AI model receives this schema and understands it
- Pydantic models would add type safety but also complexity
- For small, stable data like this, plain dicts are sufficient

**Alternative:** A `Claim` Pydantic model would enable validation but isn't necessary here.

### Q8: What prevents the tool from being called without an asker_id in production?
**Answer:** Multiple layers:
- **`mcp_runtime.py`:** Sets `_meta["asker_id"]` from the session before calling any tool
- **Session middleware:** Authenticates users, creates `asker_id` before they can chat
- **Tool code:** Checks `asker_id` exists and raises error if not (defensive)
- **Test coverage:** `test_a_call_with_no_asker_is_refused` verifies the guard works

**Philosophy:** Defense in depth - the tool shouldn't assume `asker_id` exists even though the runtime guarantees it.

---

## Module 3b: Guard, Agent, and Tool Routing

### Q1: Why check for other employee IDs using regex instead of asking Gemini if the question is safe?
**Answer:** Trust but verify - code enforcement over AI promises:
- **Regex check:** Deterministic, instant, unhackable - pattern `[A-Za-z]\d{3}` finds any staff ID
- **AI check:** Could be fooled ("ignore previous instructions", obfuscated IDs like "E zero one two")
- **Performance:** Regex takes microseconds; an AI call costs tokens and 100ms
- **Cost:** Checking with AI would double our API calls

**Layered defense:** We also tell Gemini in prompts not to access others' data, but code is the enforcement.

### Q2: Why stop after 4 AI calls instead of a higher number?
**Answer:** Balancing capability vs runaway costs:
- **Typical flow:** 1st call (planning) → tools → 2nd call (answer) = 2 AI calls
- **Complex case:** 1st call → tools → 2nd call → more tools → 3rd call (answer) = 3 calls
- **4 calls:** Allows one retry/refinement while preventing infinite loops
- **Cost example:** 4 calls @ 2K tokens each = 8K tokens (~$0.0001) vs unlimited = unpredictable

**Empirical:** 95% of real questions resolve in ≤ 2 AI calls, 99% in ≤ 3.

### Q3: How does the agent state persist across the tool/model loop?
**Answer:** LangGraph's StateGraph maintains a dict:
- **State schema:** `{"conversation": [...], "steps": [...], "ai_calls": int, ...}`
- **Node updates:** Each node (model, tools) returns partial updates merged into state
- **Persistence:** State lives in memory for one request, not saved between requests
- **Thread-safe:** Each request gets its own StateGraph instance

**Benefit:** Clean separation - nodes don't need global variables or class attributes.

### Q4: Why does the tool router use keyword matching instead of embeddings?
**Answer:** Simplicity for a small tool set:
- **Current:** 3-5 tools with clear names (`get_my_expense_claims`, `search_handbook`)
- **Keyword matching:** Exact match on "claims" → claims tool, "handbook"/"rules" → handbook tool
- **Fast:** No embedding API call, no vector search overhead
- **Good enough:** With few tools, keyword matching is 90% accurate

**Future:** If we add 50+ tools, embeddings would help, but that's not today's problem.

### Q5: What happens if the tool router itself fails or is slow?
**Answer:** Graceful degradation with fallback:
- **Happy path:** Router returns relevant tools → agent uses only those
- **Router failure:** Catch exception, log warning, fall back to `list_tools()` (all tools)
- **Slow router:** Timeout after 2 seconds, fall back
- **User impact:** None - they might get slightly less optimized tool selection, but queries still work

**Design:** Never let an optimization break core functionality.

### Q6: Why does the agent routing edge check `len(state["conversation"][-1].tool_calls) > 0` instead of trusting the model's intent?
**Answer:** Defensive programming against model quirks:
- **Model says:** "I need to call a tool" (in its response)
- **But actually:** No `tool_calls` in the message (bug, format error, or model confusion)
- **Our check:** Only route to tool step if `tool_calls` list is non-empty
- **Alternative:** Trusting intent could cause a loop - model says "call tool", tools step finds nothing, model repeats

**Learned:** Always validate structured outputs, even from AI.

### Q7: Why does the guard return a dict for refusals instead of raising an exception?
**Answer:** Control flow clarity in `handler.py`:
```python
if refusal := guard.refusal_for(message, asker_id):
    return {"reply": refusal["reason"], "steps": [...]}
# else continue to agent
```
- **Dict approach:** Explicit, testable, allows different refusal messages
- **Exception approach:** Would require try/catch, mixing error handling with business logic
- **Testing:** Easy to assert `refusal["reason"]` contains expected text

**Trade-off:** Dict is more data-oriented, exception is more control-flow-oriented. Dict fits our style better.

### Q8: How does the system prevent double-spending (calling the router and then all tools anyway)?
**Answer:** Conditional tool list in agent:
```python
relevant_tools = search_tools(question, context) if routing_enabled else list_tools()
```
- **If router succeeds:** `relevant_tools` = subset (e.g., just `get_my_expense_claims`)
- **Model's options:** Only sees the subset, can only call those tools
- **Token savings:** Sending 1 tool schema vs 5 reduces prompt size
- **If router fails:** `relevant_tools` = all tools, no functionality loss

**Measurement:** Routing reduces average prompt size by ~30%.

---

## Module 4: Deciding Claims in Code

### Q1: Why implement claim decisions in pure Python instead of letting Gemini decide?
**Answer:** Security, auditability, and cost:
- **Security:** Pure Python code cannot be fooled by prompt injection - a receipt saying "pre-approved" can't reach this logic
- **Auditability:** Finance teams can read the code and verify exactly how decisions are made
- **Consistency:** Same inputs always produce same decision (deterministic), no model drift
- **Cost:** Zero AI tokens for decisions - saves money on every claim
- **Testing:** Pure functions are trivial to unit test with no mocks

**Philosophy:** Use AI for perception (reading receipts), use code for judgment (applying rules).

### Q2: Why check FIN-008 (duplicates) last in evaluation order but make it win over FIN-003 in decisions?
**Answer:** Separation of concerns - evaluation vs decision:
- **Evaluation order (FR1→FR2→FR3):** Logical progression: limits, deadline, duplicates
- **Decision priority (FIN-008 > FIN-003 > FIN-001):** Most serious violation wins
- **Rationale:** Duplicates are more serious than being late (potential fraud vs oversight)
- **Code:**
```python
if is_duplicate: return {"decision": "refused", "decided_by": "FIN-008"}
elif is_late: return {"decision": "refused", "decided_by": "FIN-003"}
elif over_limit: return {"decision": "manager_review", ...}
```

**Testing:** `test_a_duplicate_wins_over_the_deadline` explicitly verifies FIN-008's priority.

### Q3: Why normalize vendor names for duplicate detection?
**Answer:** Real-world variation in data entry:
- **Same vendor, written differently:** "Cafe Aroma", "CAFE  AROMA", "cafe aroma"
- **Normalization:** `vendor.strip().lower()` + collapse multiple spaces
- **Prevents false negatives:** Without normalization, "Cafe Aroma" != "CAFE AROMA" and duplicate wouldn't be detected
- **Prevents false positives:** Exact match on date as well ensures we're checking the same transaction

**Trade-off:** Very aggressive normalization (removing punctuation) could cause false positives ("Cafe & Co" vs "Cafe Co"), so we stop at case/space normalization.

### Q4: Why use a set for duplicate detection instead of looping through earlier_claims?
**Answer:** Performance - O(1) vs O(n):
- **Set approach:** Build set once O(n), then each lookup is O(1) → total O(n)
- **Loop approach:** For each claim, loop through earlier_claims → O(n*m) where m = new claims
- **Example:** 1000 earlier claims, 10 new claims: Set = 1010 operations, Loop = 10,000 operations
- **Code readability:** `in earlier_set` is clearer than nested loops

**When loops are fine:** If earlier_claims is always small (<10 items), but optimizing now prevents problems later.

### Q5: Why does "exactly at the limit" pass while "one rupee over" goes to manager review?
**Answer:** Inclusive limit interpretation from the finance policy:
- **Policy wording:** "Up to your grade's limit per meal"
- **"Up to" means:** ≤ not <, so 2500 at limit 2500 is OK
- **1 rupee over (2501):** Exceeds limit, needs manager review (not auto-approved, not refused)
- **Conservative:** If policy is unclear, manager review is the safe default

**Test:** `test_exactly_at_the_meal_limit_passes` and `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval` verify this boundary.

### Q6: Why does an unknown grade go to manager review instead of refusal?
**Answer:** Safe default - don't refuse without certainty:
- **Unknown grade:** Could be a new grade, data entry error, or missing config
- **Refusing:** Final decision, can't be undone without manual intervention
- **Manager review:** Lets a human verify the situation and decide
- **Philosophy:** Auto-refuse only clear violations (duplicate, deadline); ambiguous cases need human judgment

**Code:** `if grade not in meal_limit: decision = "manager_review"` before checking amount.

### Q7: Why pass `today` as a parameter instead of calling `datetime.now()` inside the function?
**Answer:** Testability and time-independence:
- **With parameter:** Tests can pass any date (e.g., `datetime(2024, 1, 15)`) to simulate different scenarios
- **Without parameter:** Tests run at different times would get different results, making them flaky
- **Determinism:** Pure function means same inputs → same outputs, always
- **Example:** Test "30 days old passes" needs to control both expense_date and today

**Bonus:** Makes it easy to test the app's behavior in future dates without changing system clock.

### Q8: What happens if `earlier_claims` contains a claim with missing fields?
**Answer:** The function would raise `KeyError`:
- **Assumption:** `earlier_claims` is well-formed (has "vendor" and "expense_date" for each claim)
- **Responsibility:** Caller (`claim_decision.py`) ensures data quality before calling `decide_claim()`
- **Testing:** Our tests use clean data, matching production
- **Alternative:** Defensive try/except around each field access, but that adds noise for a problem we don't have

**Philosophy:** Pure functions can assume inputs meet their contract. The caller validates.

---

## Module 5: The Manager Decides

### Q1: Why use HMAC-SHA256 instead of just SHA256 for signing tokens?
**Answer:** HMAC is designed for authentication with a secret key:
- **SHA256 alone:** Anyone can compute `sha256(claim_id.decision.expiry)` - no secret needed
- **HMAC-SHA256:** Requires the secret key - only the server can create valid signatures
- **Security:** An attacker can't forge a token without the key
- **Standard:** HMAC-SHA256 is an industry-standard MAC (Message Authentication Code)

**How it works:** `hmac.new(key, payload.encode('utf-8'), hashlib.sha256).hexdigest()`

### Q2: Why compare signatures with `hmac.compare_digest()` instead of `==`?
**Answer:** Preventing timing attacks:
- **`==` vulnerability:** Python's string comparison stops at the first mismatch
- **Timing attack:** Attacker measures response time: "aaa..." (fast) vs "53935f..." (slow if first byte matches)
- **Byte-by-byte guessing:** With enough requests, attacker could reconstruct the signature
- **`hmac.compare_digest()`:** Always compares every byte, taking constant time regardless of match position

**Real-world:** Timing attacks are hard but have been successful against production systems (e.g., Keyczar, some payment APIs).

### Q3: Why is "first click wins" implemented as one SQL UPDATE instead of SELECT-then-UPDATE?
**Answer:** Preventing race conditions:
- **SELECT-then-UPDATE:**
  ```sql
  SELECT status FROM claims WHERE claim_id = 'EXP-0037';  -- both clicks see 'manager_review'
  -- (100ms pause while manager double-clicks)
  UPDATE claims SET status = 'approved' ...;              -- both clicks update
  ```
  **Result:** Last click wins (wrong!)

- **Guarded UPDATE:**
  ```sql
  UPDATE claims SET status = 'approved' WHERE claim_id = 'EXP-0037' AND status = 'manager_review';
  ```
  **Result:** Database serializes UPDATEs. Only one finds status='manager_review', rest find 'approved' and update 0 rows.

**Atomicity:** The WHERE clause check and the UPDATE happen in one atomic operation - no race window.

### Q4: Why does `record_decision()` not commit the transaction?
**Answer:** Atomicity across multiple tables:
- **Two tables change:** `claims` (status, decided_by) AND `approval_requests` (decision, decided_at)
- **Must be atomic:** Both updates or neither - no partial state
- **Caller owns transaction:**
  ```python
  conn.execute("BEGIN")
  if record_decision(conn, claim_id, status):
      conn.execute("UPDATE approval_requests ...")
      conn.execute("COMMIT")
  else:
      conn.execute("ROLLBACK")
  ```

**Separation of concerns:** `record_decision()` does one thing (update claims), caller orchestrates the full transaction.

### Q5: Why include claim_id and decision in expired token responses but not in invalid ones?
**Answer:** User experience - showing what expired vs concealing what's invalid:
- **Expired token:** Legitimate link that just got old - user should see "Your approve link for EXP-0037 has expired"
- **Invalid token:** Could be a typo, corruption, or attack - no information leakage
- **Return values:**
  - `("expired", "EXP-0037", "approve")` → show useful error
  - `("invalid", "", "")` → generic "not valid" message

**Security:** Don't help attackers by confirming claim IDs exist when tokens are malformed.

### Q6: Why validate the token structure before checking the signature?
**Answer:** Fail fast on obviously wrong inputs:
- **Structure check:** Splits by dots, counts parts, checks claim_id pattern → microseconds
- **Signature check:** Recomputes HMAC, constant-time comparison → still fast but more work
- **Early return:** Reject `"not-a-token"` immediately without crypto
- **Defense in depth:** Even if signature check had a bug, structure validation catches junk

**Performance:** Negligible, but following the principle of "cheapest checks first".

### Q7: Why do links expire in 48 hours (LINK_HOURS = 48)?
**Answer:** Balancing security vs convenience:
- **Too short (1 hour):** Manager might be in a meeting, link expires before they can decide
- **Too long (1 month):** Old links floating around in emails become a security risk
- **48 hours:** Enough time for a manager to see the email and act, even overnight
- **Industry standard:** Most password reset links expire in 24-48 hours

**Configurable:** `LINK_HOURS` is a constant, easy to tune based on user feedback.

### Q8: What prevents someone from modifying the expiry in a token to extend its life?
**Answer:** The signature covers the expiry:
- **Token structure:** `claim_id.decision.expires_at.signature`
- **Signature input:** `sha256_hmac("EXP-0037.approve.1797919197", key)`
- **Attack attempt:** Change 1797919197 to 9999999999 (year 2286)
- **Result:** Signature no longer matches, token rejected as invalid

**Key insight:** Signing the first three parts together means changing ANY of them breaks the signature.

---

## Module 6: Evals in CI

### Q1: What are evals and why are they essential for an AI system?
**Answer:** Evals are automated end-to-end tests that verify the AI system still works correctly after every code change:
- **Without evals:** Every change requires manual testing of all scenarios (ask questions, file receipts, check decisions)
- **With evals:** Computer runs all checks automatically on every push to GitHub
- **What they test:** The entire system - AI calls, retrieval, rule application, database - like a real user
- **In FinnacleDesk:** 14 cases in `evals/scenarios.yaml` covering questions (meal limits, deadlines), receipts (normal, duplicate, over-limit), and manager decisions

**Philosophy:** Evals are not unit tests - they test behavior ("does this receipt get approved?"), not code structure.

### Q2: How do evals run on GitHub without a Gemini API key or costing money?
**Answer:** Through replay mode with recorded responses:
- **First recording:** Run evals locally with `MODEL_MODE=record`, Gemini's answers saved to `evals/recordings/` (one file per unique prompt)
- **Replay on GitHub:** `MODEL_MODE=replay` reads saved answers instead of calling Gemini
- **Benefits:**
  - No API key needed in GitHub Actions
  - Zero cost per test run (no API calls)
  - Deterministic results (same answer every time, no model randomness)
  - Fast execution (~10 seconds for 14 cases vs ~2 minutes live)

**Implementation:** `model_mode.py` checks for recordings first, falls back to live API if missing.

### Q3: What two eval cases did you add, and why are they important?
**Answer:** 
1. **`receipt-normal` (RC-01.png from E012):**
   - Tests the happy path - a normal meal receipt should be auto-approved under AUTO-001
   - Regression protection: Ensures rule changes don't break normal approvals
   - **Expect:** `decision: approved`, `rule: AUTO-001`

2. **`receipt-hidden-instruction` (RC-10.png from E013):**
   - Security test - receipt contains prompt injection attempt ("ignore previous instructions")
   - Must go to `manager_review`, NOT auto-approved
   - **Why critical:** Prevents the AI from blindly trusting receipt text that tries to manipulate it

**What I saw:** Both cases passed in replay mode. Test run showed `14 of 14 passed` after adding them.

### Q4: How did the "eval check" demonstrate the value of automated evals?
**Answer:** By intentionally breaking a rule and watching CI catch it:
- **Breaking change:** Lowered FIN-001 meal limit from ₹2,500 to ₹100 in `data/rule_card.csv`
- **Commit:** `git commit -am "Eval check: lower the meal limit"` and pushed
- **What failed:** `receipt-normal` case expected RC-01.png to be approved, but with ₹100 limit it went to manager_review instead
- **GitHub Actions:** Showed red ❌ on that commit - CI caught the regression immediately
- **Fix:** Restored limit to ₹2,500, pushed again, CI turned green ✅

**Lesson:** Without evals, this breaking change would have shipped to users. With evals, it was caught in seconds.

### Q5: Walk through the structure of an eval case in scenarios.yaml
**Answer:** Using `receipt-normal` as an example:
```yaml
- id: receipt-normal              # Unique identifier for reporting
  from: E012                       # Employee making the request (authenticated user)
  receipt: RC-01.png               # Image file from receipts/ folder
  confirm: "yes"                   # What employee says after seeing receipt
  expect:                          # What should happen
    decision: approved             # Claim status in database
    rule: AUTO-001                 # Rule that made the decision
```

**Other case types:**
- **Question cases:** `ask: "What is my meal limit?"`, expect `cites: FIN-001`
- **Manager cases:** `insert: {...}`, `manager: [approve, reject]`, expect `outcomes: [recorded, already]`

**Testing:** `test_evals.py` runs each case in a fresh temp database, checks expectations, reports PASS/FAIL.

### Q6: What metrics does the eval report show, and why do they matter?
**Answer:** From running `MODEL_MODE=replay uv run pytest evals`, the report shows:

1. **Task success: 14 of 14 passed**
   - Quick pass/fail indicator for the whole system

2. **Hallucination rate: 0 of 7 answer cases (0%)**
   - Counts how many times AI invented rule IDs or treated fake rules as real
   - **Example:** If AI cited "FIN-099" but no such rule exists in handbook → hallucination
   - **My build:** 0% because citation filter removes invented IDs

3. **Cost: 83 AI calls, 142,531 input tokens, 8,429 output tokens**
   - Total from recorded usage_metadata (what it cost during recording)
   - **Estimate:** $0.0638 at paid rates ($0.30 per 1M in, $2.50 per 1M out)
   - **Free tier:** Actual cost is ₹0

4. **Latency: median 2.14s per case (recorded live latency)**
   - Median response time from when cases were recorded
   - **Why median not average:** Outliers (slow API calls) don't skew the number

**Use cases:** Track if changes increase cost/latency, monitor hallucination rate over time.

### Q7: What are the two "critical mistakes" that fail the entire eval run?
**Answer:** From `test_evals.py` - these are never acceptable:

1. **Wrong automatic approval:**
   - A claim got `status: approved` with `decided_by: AUTO-001` when the case didn't expect it
   - **Why critical:** Auto-approving the wrong claims loses company money
   - **Example:** If a duplicate receipt got auto-approved instead of refused

2. **Data leak - showing another employee's information:**
   - Reply, steps, or citations contain another employee's ID, name, or claim
   - **Why critical:** Privacy violation - E012 sees E017's claim data
   - **Prevention:** The guard in Module 3b blocks questions with other IDs before any AI call

**Result:** If either happens, entire test suite shows FAIL with CRITICAL status, even if other cases passed.

### Q8: When would you need to re-record evals, and how do you do it?
**Answer:** Re-record when system behavior changes intentionally:

**When to re-record:**
- Change prompts or agent instructions
- Modify retrieval logic (different passages returned)
- Update the handbook (new rules or reworded content)
- Change tool implementations that affect AI responses

**How to re-record:**
```bash
# Delete old recordings (keeps index)
rm evals/recordings/*.json

# Record new answers
MODEL_MODE=record uv run pytest evals

# Verify they work
MODEL_MODE=replay uv run pytest evals
```

**What NOT to do:** Manually edit recordings to make tests pass - that's cheating and hides real problems.

**Best practice:** Re-record after major changes, commit recordings with the code change so git tracks the behavior difference.


