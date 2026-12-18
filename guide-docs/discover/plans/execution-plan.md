# Execution Plan - Module 1

## Files to Change

### 1. `gemini_client.py`
**What changes:** Fill in the body of the `call_gemini()` function (currently raises `NotImplementedError`).

**Why:** This is the only piece missing. Everything else—the imports, the model name, the error class, the traceable decorator, and all the other system components—already works.

**What stays the same:**
- All imports at the top
- `MODEL_NAME = "gemini-3.5-flash-lite"`
- `GeminiAPIError` class definition
- The `@traceable` decorator line above `call_gemini()`
- The function signature: `def call_gemini(message_text: str, system_instruction: str) -> dict:`
- The docstring

**What I'll add:**
- A helper function decorated with `@retry` from tenacity to handle the retry logic
- Logic to create the Gemini client and call `generate_content()`
- Logic to extract the answer text and token counts from the response
- Timing measurement to calculate duration
- Error handling that raises `GeminiAPIError` after retry exhaustion

---

## Tests to Write

**No new tests.** The locked test file `tests/test_module1.py` already contains all the tests needed:
- `test_it_returns_the_answer()` - checks the reply text
- `test_it_returns_the_real_token_counts()` - verifies token counts are real
- `test_it_sends_the_question_and_the_instruction()` - confirms correct API call
- `test_it_reports_how_long_the_call_took()` - checks duration exists
- `test_a_failure_is_retried()` - verifies retry on failure
- `test_it_gives_up_after_three_attempts()` - confirms 3-attempt limit
- `test_live_gemini_answers()` - live test (skipped unless RUN_LIVE=1)

I'll run these tests to verify the implementation works.

---

## Tests to Run

After implementing `call_gemini()`, I will run:

1. **`uv run pytest tests/test_module1.py`** - All unit tests must pass (live test skipped)
2. **`uv run ask.py "What is FinnacleDesk?" --as E012`** - CLI must return a reply with real token counts > 0
3. **`uv run check.py`** - All checks must show PASS

---

## What I Will NOT Do

- Change `handler.py`, `main.py`, `ask.py`, `check.py`, or any files in `ui/`
- Modify `tests/test_module1.py` (it's locked)
- Change the `@traceable` decorator or its parameters
- Modify `pyproject.toml` or any library versions
- Add logging that prints or exposes the API key
- Add extra features beyond what the requirements specify
- Create additional validation or error handling beyond retry + GeminiAPIError

---

## Work Estimate

This is **one small unit of work**: implement one function body (~30-40 lines of code) that calls an API with retry logic and returns the structured response.
