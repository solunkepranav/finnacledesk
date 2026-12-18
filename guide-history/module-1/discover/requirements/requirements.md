# Requirements: Module 1 - The Gemini Call

## Goal
Implement `call_gemini()` in `gemini_client.py` to send user questions to Google's Gemini API and return answers with accurate token counts for cost tracking. The function must handle API failures gracefully with automatic retries, ensuring the helpdesk remains reliable even when Gemini is overloaded.

## Functional Requirements

### FR1: Send question to Gemini and return answer with token counts
The function accepts a message text and system instruction, calls Gemini's API, and returns a dict containing:
- `reply`: the answer text from Gemini
- `usage_metadata`: dict with `input_tokens`, `output_tokens`, `total_tokens` (read from response's `usage_metadata`)
- `duration`: total seconds elapsed, including any retries

**Test:** `test_it_returns_the_answer()` and `test_it_returns_the_real_token_counts()` verify the return structure and that token counts come from the response, not estimates.

### FR2: Retry failed calls up to 3 attempts with exponential backoff
If the API call fails, retry automatically with increasing wait times (1s min, 4s max). After 3 failed attempts, raise `GeminiAPIError` with a descriptive message. Handler.py catches this and shows users a friendly "try again later" message.

**Test:** `test_a_failure_is_retried()` and `test_it_gives_up_after_three_attempts()` verify retry behavior with fake failures.

### FR3: Use correct Gemini API method with system instruction
Call Gemini using `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))` and `client.models.generate_content()` with the specified model, message contents, and system instruction in a `GenerateContentConfig`.

**Test:** `test_it_sends_the_question_and_the_instruction()` verifies the API call structure and parameters.

### FR4: Treat empty responses as errors
If Gemini returns a successful response but with empty or missing text, raise `GeminiAPIError` rather than returning an empty reply. This prevents the helpdesk from showing blank answers.

**Test:** Manual verification during integration testing (no specific unit test for this case).

### FR5: Measure total duration including retry waits
The `duration` field measures wall-clock time from function start to return, including time spent waiting between retries. This reflects actual user-perceived latency.

**Test:** `test_it_reports_how_long_the_call_took()` verifies duration is returned as a number >= 0.

## Guardrails

### G1: API key security
The Gemini API key is read exclusively from the `GEMINI_API_KEY` environment variable (loaded from `.env` by `load_dotenv()`). The key must never be printed to console, logged to files, or included in error messages.

**Enforcement:** Code uses `os.getenv("GEMINI_API_KEY")` only. The Finish stage includes a key-check command that searches staged files for leaked keys.

### G2: Token count accuracy
Token counts must always come from the API response's `usage_metadata` fields. Never estimate, default to zero, or calculate token counts, as LangSmith cost tracking depends on these exact numbers.

**Enforcement:** Code reads `usage_metadata.prompt_token_count`, `candidates_token_count`, and `total_token_count` directly. If these fields are missing, the function will fail with an AttributeError rather than return incorrect data.

### G3: Preserve existing integrations
The `@traceable` decorator above `call_gemini()` must remain unchanged, as it sends trace data to LangSmith. No other files (handler.py, main.py, check.py, ask.py, ui/, or the locked test file) may be modified.

**Enforcement:** Execution plan specifies only `gemini_client.py` changes. Code and test run stage verifies all given files remain unchanged.

## Implementation Decisions (from student's answers)

1. **Retry scope (Q1: Answer A):** Retry on any exception during the API call, not just specific error types
2. **Duration measurement (Q2: Answer A):** Include all retry waits in the duration measurement
3. **Empty response handling (Q3: Answer B):** Raise GeminiAPIError if response text is empty or missing
4. **Token validation (Q4: Answer A):** Assume usage_metadata exists with all three fields; fail immediately if not

## Success Criteria

All three checks pass with real output:

1. `uv run pytest tests/test_module1.py` - all tests pass (live test skipped)
2. `uv run ask.py "What is FinnacleDesk?" --as E012` - returns a reply with non-zero token counts
3. `uv run check.py` - every check passes
