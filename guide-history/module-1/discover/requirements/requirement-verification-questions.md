# Requirements Verification Questions - Module 1

## Question 1: Response handling when Gemini returns no text
When Gemini's response has no text content (empty or missing), should `call_gemini()` return an empty string `""` for the reply field?

**Options:**
- A) Yes, return `""` (as the docstring says)
- B) Raise GeminiAPIError 
- C) Retry the call
- D) Other (please describe)

**Recommended:** A - The docstring specifies returning `""` if there is no text.

[Answer]: D - Mention "No response obtained."

---

## Question 2: What exceptions should trigger a retry?
Which exceptions from the Gemini API should cause a retry attempt (versus immediately raising GeminiAPIError)?

**Options:**
- A) Only network/connection errors and 5xx server errors
- B) All exceptions except authentication/API key errors (4xx client errors fail immediately)
- C) All exceptions should be retried
- D) Other (please describe)

**Recommended:** C - Retry all exceptions to maximize reliability. The tests use RuntimeError for 503 overload, suggesting we retry broadly.

[Answer]: C - Retry all exceptions to maximize reliability. The tests use RuntimeError for 503 overload, suggesting we retry broadly.

---

## Question 3: Error message content
When all 3 retry attempts fail, what should the GeminiAPIError message contain?

**Options:**
- A) Just "Gemini API failed after 3 attempts"
- B) Include the last exception's message
- C) Include details about all attempts
- D) Other (please describe)

**Recommended:** A - The spec says "a short message". Handler.py shows the user a generic message, not the exception detail.

[Answer]: A - The spec says "a short message". Handler.py shows the user a generic message, not the exception detail.

---

## Question 4: Duration tracking across retries
Should the `duration` field include the time spent waiting between retry attempts?

**Options:**
- A) Yes, include all time from first attempt to final response (including waits)
- B) No, only count actual API call time
- C) Track both separately
- D) Other (please describe)

**Recommended:** A - The user wants to know total time the function took, including retries and waits. This matches real-world "how long did my request take" measurement.

[Answer]: A - The user wants to know total time the function took, including retries and waits. This matches real-world "how long did my request take" measurement.

---

## Question 5: Token count field names
The response's usage_metadata has `prompt_token_count`, `candidates_token_count`, `total_token_count`, but the return dict needs `input_tokens`, `output_tokens`, `total_tokens`. Confirm these mappings:
- prompt_token_count → input_tokens
- candidates_token_count → output_tokens  
- total_token_count → total_tokens

**Options:**
- A) Yes, those mappings are correct
- B) Different mapping needed (please specify)
- C) Other (please describe)

**Recommended:** A - The test file and handler.py confirm these field names.

[Answer]: A

---

## Question 6: API key validation
Should `call_gemini()` check if GEMINI_API_KEY exists before calling the API, or let the genai.Client raise its own error?

**Options:**
- A) Let genai.Client handle it (will raise an exception, which gets retried, then becomes GeminiAPIError)
- B) Check first and raise GeminiAPIError immediately if missing
- C) Check first and log a warning
- D) Other (please describe)

**Recommended:** A - Simpler, and check.py validates the key exists. If the key is wrong or missing, Gemini will reject it, and we'll retry then fail appropriately.

[Answer]: D - Check once, raise GeminiAPIError and then log

---

## Assumptions

1. **Timing precision**: Duration will be measured using `time.time()` before and after the entire operation (including retries), rounded to a reasonable precision (e.g., 2-3 decimal places for seconds).

2. **Tenacity configuration**: Using tenacity's `@retry` decorator with `stop=stop_after_attempt(3)` and `wait=wait_exponential(multiplier=1, min=1, max=4)` will provide the required exponential backoff behavior.

3. **System instruction format**: The `types.GenerateContentConfig(system_instruction=system_instruction)` format is correct per the genai library's API (confirmed by test file expectations).

4. **Model name constant**: `MODEL_NAME = "gemini-3.5-flash-lite"` is already defined and correct for this project.

5. **Empty response handling**: If `response.text` is None or missing, we'll return `""` as the docstring specifies.

6. **Exception wrapping**: When all retries are exhausted, tenacity will raise the last exception, which we'll catch and wrap in GeminiAPIError.

Please review these questions and assumptions. Mark your answers in the [Answer]: lines above, or confirm that all recommendations are acceptable.
