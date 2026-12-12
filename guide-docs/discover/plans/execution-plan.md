# Execution Plan - Module 1: The Gemini Call

## Files to Change

### 1. `gemini_client.py` (modify)
Fill in the body of `call_gemini(message_text, system_instruction)` function (lines after the docstring, before the current `raise NotImplementedError`).

**What changes:**
- Replace the `raise NotImplementedError(...)` line with the implementation
- Add a retry decorator (`@retry`) from tenacity above the inner API call logic
- Implement timing measurement using `time.time()`
- Call Gemini API using genai.Client
- Extract response text and token counts from Gemini's response
- Return dict with `reply`, `usage_metadata`, and `duration` fields

**What stays the same:**
- All imports at the top (already has everything needed)
- `MODEL_NAME` constant
- `GeminiAPIError` class definition
- `@traceable` decorator line above `call_gemini()`
- Function signature and docstring

## Tests to Run

### Unit tests
`uv run pytest tests/test_module1.py`
- Expects all tests to pass except the `@pytest.mark.live` test (skipped by default)
- Tests use a fake Gemini client, so no API key needed for these

### CLI integration test
`uv run ask.py "What is FinnacleDesk?" --as E012`
- Uses the real Gemini API (requires GEMINI_API_KEY in .env)
- Should print JSON response with reply text and usage showing token counts > 0

### Full system check
`uv run check.py`
- Runs 7 checks including environment settings, endpoints, Gemini API, and handler
- All checks must show PASS

## What We Will NOT Do

1. **Not changing any other files** - `handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, and `tests/test_module1.py` are given and work correctly
2. **Not modifying pyproject.toml** - Library versions stay as specified
3. **Not adding logging of API key** - Key stays secure in .env
4. **Not changing the @traceable decorator** - LangSmith tracing works as-is
5. **Not adding extra error handling in handler.py** - It already converts GeminiAPIError to user-friendly messages
6. **Not optimizing or refactoring existing code** - Scope is strictly the call_gemini() body

## Implementation Approach

This is a single unit of work: implement one function body. The approach:

1. **Wrap the API call with retry logic** - Use tenacity's `@retry` decorator on a helper function, or use `Retrying()` context manager
2. **Measure total timing** - Capture `start_time` before retry logic, calculate duration after
3. **Call Gemini** - Create client, call generate_content with the specified parameters
4. **Extract data** - Pull text and token counts from response
5. **Handle missing text** - Return empty string if response.text is None or missing
6. **Return structured dict** - With all three required fields

The implementation will be approximately 15-20 lines of actual code inside the function body.
