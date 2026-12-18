# Code Generation Plan: Module 1 - The Gemini Call

## Implementation Steps

### Step 1: Set up timing measurement
- [x] Add `start_time = time.time()` at the beginning of `call_gemini()` to capture when the function starts
- [x] This timestamp will be used to calculate total duration including retries

### Step 2: Create the inner retry function
- [x] Define `_make_call()` function inside `call_gemini()` that contains the actual API logic
- [x] Decorate it with `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))`
- [x] Inside `_make_call()`: create client using `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] Create config using `types.GenerateContentConfig(system_instruction=system_instruction)`
- [x] Call `client.models.generate_content(model=MODEL_NAME, contents=message_text, config=config)`
- [x] Return the response object

### Step 3: Call the retry function and extract the response
- [x] Wrap the call to `_make_call()` in a try-except block
- [x] In the try block: call `response = _make_call()`
- [x] Extract reply text using `getattr(response, "text", "")` to safely handle missing text attribute
- [x] Validate that reply is not empty; if empty, raise `GeminiAPIError("Gemini returned empty response")`

### Step 4: Extract and format token counts
- [x] Access `usage = response.usage_metadata`
- [x] Create `usage_metadata` dict with three keys:
  - `"input_tokens": usage.prompt_token_count`
  - `"output_tokens": usage.candidates_token_count`
  - `"total_tokens": usage.total_token_count`

### Step 5: Calculate duration and return success response
- [x] Calculate `duration = time.time() - start_time`
- [x] Return dict with three keys: `"reply"`, `"usage_metadata"`, `"duration"`

### Step 6: Handle all failures
- [x] In the except block (catches any Exception after all retries exhausted)
- [x] Log the error using `logger.error(f"Gemini API failed after retries: {e}")`
- [x] Raise `GeminiAPIError(f"Gemini API failed after 3 attempts")`

## Checklist Verification Before Moving to Next Stage

### Code structure checks
- [x] The `@traceable` decorator line above the function remains unchanged
- [x] Function signature `def call_gemini(message_text: str, system_instruction: str) -> dict:` unchanged
- [x] Docstring unchanged
- [x] Uses `genai.Client` with `os.getenv("GEMINI_API_KEY")`
- [x] Uses `types.GenerateContentConfig(system_instruction=...)`
- [x] Retry decorator uses `stop_after_attempt(3)` and `wait_exponential`

### Implementation decision checks
- [x] Empty text raises `GeminiAPIError` (Q3 answer B)
- [x] Duration includes retry waits (measured from start_time before retry function)
- [x] Any exception triggers retry (no filtering by exception type)
- [x] Token counts read directly from `usage_metadata` attributes (will fail if missing)
