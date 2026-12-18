# Execution Plan: Module 1 - The Gemini Call

## Files to Change

### 1. `gemini_client.py`
**Action:** Fill the body of `call_gemini()` function (currently raises `NotImplementedError`)

**Changes:**
- Create inner function `_make_call()` that creates a Gemini client and calls `generate_content()`
- Decorate `_make_call()` with tenacity's `@retry` using `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`
- Measure total wall-clock time from function start to return using `time.time()`
- Call `_make_call()` within a try-except block
- Extract reply text from response (use `getattr(response, "text", "")`)
- Validate reply is not empty; raise `GeminiAPIError` if it is
- Extract token counts from `response.usage_metadata` (prompt_token_count → input_tokens, candidates_token_count → output_tokens, total_token_count → total_tokens)
- Return dict with `reply`, `usage_metadata`, and `duration`
- In except block, raise `GeminiAPIError` with message "Gemini API failed after 3 attempts"

**What stays unchanged:**
- All imports at the top
- `MODEL_NAME` constant
- `GeminiAPIError` class definition
- `@traceable` decorator line above `call_gemini()`
- Function signature and docstring

## Files That Will NOT Change

- `handler.py` - already handles `GeminiAPIError` correctly
- `main.py` - FastAPI server routes
- `ask.py` - CLI tool
- `check.py` - validation script
- `ui/` directory - chat page HTML/CSS/JS
- `tests/test_module1.py` - locked test file
- `pyproject.toml` - dependencies and versions stay as given
- `.env` - API keys stay in environment

## Tests to Run

### 1. Unit tests
**Command:** `uv run pytest tests/test_module1.py -v`

**Expected:** All tests pass except `test_live_gemini_answers` (skipped because RUN_LIVE not set)

**Tests verify:**
- Returns answer text and correct token counts structure
- Token counts come from response, not estimates
- Sends correct parameters to Gemini API
- Reports duration >= 0
- Retries on failure (1 failure + 1 success = 2 calls)
- Gives up after 3 attempts and raises GeminiAPIError

### 2. Integration test via CLI
**Command:** `uv run ask.py "What is FinnacleDesk?" --as E012`

**Expected:** JSON output with:
- `reply` field containing Gemini's answer
- `usage` field showing `input_tokens`, `output_tokens`, `total_tokens` all > 0
- `steps` field showing AI call with token count

### 3. Full system check
**Command:** `uv run check.py`

**Expected:** All 7 checks pass:
- Environment settings (.env has all required keys)
- Chat page (GET / returns HTML)
- Employees endpoint (GET /api/employees returns staff list)
- Chat endpoint (POST /api/chat returns reply, steps, usage)
- Gemini API (test call succeeds)
- LangSmith tracing (configured)
- Handler function (returns a reply)

## What We Will NOT Do

- Change any files outside `gemini_client.py`
- Modify the `@traceable` decorator or its parameters
- Add new dependencies beyond what's in `pyproject.toml`
- Implement conversation history (that's Module 3)
- Implement image handling (Module 2)
- Add extra error handling in handler.py (already complete)
- Create a web UI test beyond what check.py does
- Write additional unit tests (the locked tests are sufficient)

## Estimated Work

This is one small unit of work: implementing one 40-line function in one file, then running three test commands to verify it works.
