# Requirements - Module 1: The Gemini Call

## Goal
Fill the body of `call_gemini(message_text, system_instruction)` in `gemini_client.py` so FinnacleDesk can reliably ask Gemini questions and report accurate token usage for cost tracking.

## Functional Requirements

### FR1: Call Gemini API with message and system instruction
The function must call Google's Gemini API using `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))` and `client.models.generate_content()`, passing:
- `model=MODEL_NAME` (the constant "gemini-3.5-flash-lite")
- `contents=message_text` (the user's question)
- `config=types.GenerateContentConfig(system_instruction=system_instruction)` (the system prompt)

**Test:** `test_it_sends_the_question_and_the_instruction` verifies the model name, message text, and system instruction are sent correctly.

### FR2: Return Gemini's answer text
Extract the response text from Gemini's reply and return it in the `reply` field. If the response has no text (empty or missing), return an empty string `""`.

**Test:** `test_it_returns_the_answer` checks that the reply field contains Gemini's response text.

### FR3: Return real token counts from Gemini
Read token counts from the response's `usage_metadata` and map them to the return dict:
- `usage_metadata.prompt_token_count` → `usage_metadata["input_tokens"]`
- `usage_metadata.candidates_token_count` → `usage_metadata["output_tokens"]`
- `usage_metadata.total_token_count` → `usage_metadata["total_tokens"]`

Never estimate or invent token counts. LangSmith calculates cost from these numbers.

**Test:** `test_it_returns_the_real_token_counts` verifies all three token count fields match Gemini's usage_metadata exactly.

### FR4: Retry failed calls with exponential backoff
When a call fails (any exception), retry it automatically. Allow at most 3 attempts in all, with exponentially increasing wait times between attempts (1 second, then up to 4 seconds). Use tenacity's `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`.

**Test:** `test_a_failure_is_retried` confirms a failed first attempt is retried and succeeds on the second attempt.

### FR5: Raise GeminiAPIError after all retries fail
If all 3 attempts fail, raise `GeminiAPIError` with the message "Gemini API failed after 3 attempts". The handler will convert this to a friendly user message.

**Test:** `test_it_gives_up_after_three_attempts` verifies exactly 3 attempts are made before raising GeminiAPIError.

### FR6: Track and return call duration
Measure the total time from start to finish, including all retry attempts and wait times. Return the duration in seconds in the `duration` field.

**Test:** `test_it_reports_how_long_the_call_took` checks that duration is a number >= 0.

## Guardrails

### G1: API key security
The API key must be read from the `GEMINI_API_KEY` environment variable (loaded from `.env` by the existing `load_dotenv()` call). The key must never be printed to logs, written to files, or exposed in any output.

**Enforcement:** The function uses `os.getenv("GEMINI_API_KEY")` to read the key. No logging or printing of the key value. The finish checklist includes a staged file scan for exposed keys.

**Test:** Manual review during Finish stage with `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` (must find nothing).

### G2: Preserve existing code structure
Only the body of `call_gemini()` may be modified. The given files (`handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, `tests/test_module1.py`) and the existing imports, constants, error class, and `@traceable` decorator in `gemini_client.py` must not be changed.

**Enforcement:** Code review before commit. The execution plan lists only `gemini_client.py` as modified.

**Test:** Manual review of changed files during Finish stage.

### G3: Library versions remain pinned
The library versions in `pyproject.toml` must not be changed. If a version seems incorrect, verify against PyPI rather than changing it.

**Enforcement:** No modifications to `pyproject.toml`.

**Test:** Manual review during code generation - if a version question arises, check PyPI first.

## Success Criteria

The module is complete when these three checks pass with real output:

1. **Unit tests pass:** `uv run pytest tests/test_module1.py` shows all tests passed (live test skipped)
2. **CLI test works:** `uv run ask.py "What is FinnacleDesk?" --as E012` prints a reply with token counts > 0 in the usage section
3. **Full system check passes:** `uv run check.py` shows PASS for every check including "Gemini API" and "Chat Endpoint"
