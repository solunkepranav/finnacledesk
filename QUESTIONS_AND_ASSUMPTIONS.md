# Questions and Assumptions for Module 1 Implementation

## Questions Requiring Your Decision

### Question 1: Which exceptions should trigger a retry?

The test uses generic `RuntimeError`, but in production we need to decide what to retry.

**A.** Retry on ANY exception from the Gemini API call ✓ RECOMMENDED  
**B.** Retry only on specific HTTP errors (503, 429, 500, etc.)  
**C.** Retry only on network/connection errors  
**D.** Check the exception message for "overloaded", "rate limit", etc.  
**E.** Other — please describe

**Recommendation:** A — The test expects generic exceptions to be retried, and we don't know all Gemini's error types yet, so retrying everything is safest for a helpdesk that must stay online.

[Answer]:A

---

### Question 2: What should duration measure?

The function returns `duration` in seconds, but should this include retry waits?

**A.** Total elapsed time from call start to finish, including all retries and waits ✓ RECOMMENDED  
**B.** Only the sum of actual API call times (exclude wait periods)  
**C.** Only the final successful API call time  
**D.** Only the first API call attempt time  
**E.** Other — please describe

**Recommendation:** A — Users care about total latency ("how long did my question take?"), not just API call time.

[Answer]:A

---

### Question 3: How should we handle a successful response with empty text?

If Gemini returns HTTP 200 with valid usage_metadata but `text=""` or `text` is missing.

**A.** Return empty string "" as the reply (treat as valid) ✓ RECOMMENDED  
**B.** Raise GeminiAPIError (treat as failure)  
**C.** Retry up to 3 times, then raise GeminiAPIError  
**D.** Return a default message like "No response from AI"  
**E.** Other — please describe

**Recommendation:** A — The docstring says return `""` if there is no text, and Gemini might legitimately return empty on certain prompts.

[Answer]:B

---

### Question 4: Should we validate that usage_metadata exists and has all three counts?

The token counts are critical for LangSmith cost tracking.

**A.** Assume usage_metadata always exists and has all three fields (fail if not) ✓ RECOMMENDED  
**B.** Default missing counts to 0  
**C.** Retry the call if usage_metadata is missing  
**D.** Raise GeminiAPIError immediately if usage_metadata is incomplete  
**E.** Other — please describe

**Recommendation:** A — The docstring says "read from the response's usage_metadata", implying it's always there; if not, that's an unexpected API change we should detect immediately.

[Answer]:A

---

## Non-Decision Assumptions

These are technical implementation details I'll follow from the given requirements:

1. **API key security**: Key comes from `os.getenv("GEMINI_API_KEY")`, never logged or exposed
2. **Retry configuration**: Exactly `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)` as specified
3. **Tenacity usage**: Use `@retry` decorator for clean retry logic
4. **GeminiAPIError message**: Short message like "Gemini API failed after 3 attempts"
5. **Library versions**: Keep all versions in `pyproject.toml` unchanged
6. **Return structure**: Dict with keys `reply`, `usage_metadata`, `duration` as documented
7. **Token field names**: Map `prompt_token_count` → `input_tokens`, `candidates_token_count` → `output_tokens`, `total_token_count` → `total_tokens`
