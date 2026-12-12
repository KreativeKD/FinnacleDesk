# Code Generation Plan - Module 1: The Gemini Call

## Implementation Steps

### Step 1: Create the retry-wrapped API call helper
- [x] Define an inner function `_make_api_call()` inside `call_gemini()` that performs the actual Gemini API call
- [x] Decorate it with `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))`
- [x] Inside the helper: create `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] Call `client.models.generate_content(model=MODEL_NAME, contents=message_text, config=types.GenerateContentConfig(system_instruction=system_instruction))`
- [x] Return the response object

**Why this approach:** The retry decorator will automatically handle the 3 attempts with exponential backoff. By wrapping just the API call, we can measure total duration outside the retry logic.

### Step 2: Add timing measurement
- [x] At the start of `call_gemini()`, capture `start_time = time.time()`
- [x] After the API call completes (or fails), calculate `duration = time.time() - start_time`

**Why this approach:** Measuring at the outer function level captures the total time including all retries and waits, which is what users need to know.

### Step 3: Wrap the retry call in try-except
- [x] Wrap the call to `_make_api_call()` in a try-except block
- [x] Catch all exceptions (tenacity will raise the last exception after 3 failed attempts)
- [x] In the except block, raise `GeminiAPIError("Gemini API failed after 3 attempts")`

**Why this approach:** Tenacity's retry decorator will catch and retry exceptions automatically. After exhausting retries, it re-raises the last exception, which we convert to our custom error type.

### Step 4: Extract response data
- [x] After successful API call, extract `reply_text = response.text if hasattr(response, 'text') and response.text else ""`
- [x] Extract token counts from `response.usage_metadata`: `prompt_token_count`, `candidates_token_count`, `total_token_count`

**Why this approach:** The `hasattr` check with fallback to empty string handles cases where Gemini returns no text. Reading directly from usage_metadata ensures we use real counts, never estimates.

### Step 5: Build and return the result dict
- [x] Create the return dictionary with three keys:
  - `"reply"`: the extracted reply text
  - `"usage_metadata"`: dict with `"input_tokens"`, `"output_tokens"`, `"total_tokens"` mapped from the response
  - `"duration"`: the calculated duration in seconds
- [x] Return this dictionary

**Why this approach:** This structure matches what handler.py expects and what the tests verify. The field name mappings (prompt→input, candidates→output) match the existing code conventions.

## Technical Details

**Imports needed:** All already present (time, os, genai, types, traceable, retry, stop_after_attempt, wait_exponential)

**Constants used:** `MODEL_NAME = "gemini-3.5-flash-lite"` (already defined)

**Error handling:** Tenacity handles retries automatically. We only need to catch the final exception and wrap it in GeminiAPIError.

**Testing strategy:** 
- Unit tests use a fake client, so they test the structure without hitting the real API
- CLI test and check.py test the real API integration
- Run unit tests first to catch structure issues before using API quota

## Expected Result

The function body will be approximately 20-25 lines total:
- Inner function definition with decorator: ~5 lines
- Timing and try-except wrapper: ~3 lines  
- API call invocation: ~1 line
- Response extraction: ~4 lines
- Result dict construction: ~6 lines
- Error handling: ~2 lines

All existing code (imports, constants, decorator, docstring) remains unchanged.
