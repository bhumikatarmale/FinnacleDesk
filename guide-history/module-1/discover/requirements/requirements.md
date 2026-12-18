# Requirements - Module 1: Gemini API Call

## Goal

Implement the `call_gemini()` function so FinnacleDesk can send employee questions to Google's Gemini AI and receive answers with accurate token usage information for cost tracking.

## Functional Requirements

### FR1: Send Question to Gemini
The function must call Gemini's API with the employee's question text and the system instruction that tells Gemini it's a help desk assistant.

**Implementation:** Use `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))` to create a client, then call `client.models.generate_content()` with `model=MODEL_NAME`, the message text as `contents`, and a `GenerateContentConfig` that includes the system instruction.

**Test:** `test_it_sends_the_question_and_the_instruction()` verifies the model name, message text, and system instruction are all passed correctly.

---

### FR2: Return Answer Text and Token Counts
The function must return a dict containing:
- `reply`: the answer text from Gemini (empty string `""` if the response has no text)
- `usage_metadata`: a dict with `input_tokens`, `output_tokens`, and `total_tokens` read from the response's `usage_metadata` attributes (`prompt_token_count`, `candidates_token_count`, `total_token_count`)
- `duration`: the total seconds the call took, including any retries

The token counts must be the real values from Gemini's response, never estimated or invented, because LangSmith uses them to calculate the cost of each call.

**Test:** `test_it_returns_the_real_token_counts()` checks that the returned tokens match what Gemini's response provides. `test_it_reports_how_long_the_call_took()` checks that duration is a number >= 0.

---

### FR3: Retry on Failure
If the API call fails for any reason (network issue, rate limit, server overload), the function must retry the call. It retries at most 3 times total (not 3 retries after the first attempt—3 attempts including the first one), waiting longer between each attempt.

The wait times grow exponentially: start at 1 second, double each time, with a maximum of 4 seconds. For example with tenacity: `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`.

**Test:** `test_a_failure_is_retried()` shows that one failure followed by success results in 2 total calls.

---

### FR4: Raise Error After 3 Failed Attempts
If all 3 attempts fail, the function must raise a `GeminiAPIError` with a short message like "Failed after 3 attempts". The handler will convert this into a friendly message for the employee.

**Test:** `test_it_gives_up_after_three_attempts()` verifies that after 3 failures, a `GeminiAPIError` is raised and exactly 3 calls were made.

---

## Guardrails

### G1: API Key Security
The API key must stay in the `.env` file and must never be printed to logs, written to any file, or included in error messages.

**How enforced:** The function reads the key with `os.getenv("GEMINI_API_KEY")` and passes it directly to the Gemini client. The key is never assigned to a variable that gets logged or printed.

**Test:** Manual inspection during Finish stage with the key check command: `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` must find nothing.

---

### G2: Preserve LangSmith Tracing
The existing `@traceable` decorator above `call_gemini()` must remain unchanged so that LangSmith can record each call with its model name, token counts, and calculated cost.

**How enforced:** No changes to the decorator line or its parameters. The function returns the dict structure that LangSmith expects (with the `usage_metadata` field).

**Test:** Code review during the Code Generation Plan stage confirms the decorator is untouched. `uv run check.py` verifies LangSmith tracing is configured.

---

### G3: No Changes to Given Files
The files `handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, and `tests/test_module1.py` must not be modified. Only `gemini_client.py` changes (specifically the body of `call_gemini()`).

**How enforced:** Code review during Execution Plan and Code Generation Plan stages.

**Test:** Manual inspection—no changes appear in those files when reviewing the code.

---

## Success Criteria

The module is complete when:

1. **All unit tests pass:** `uv run pytest tests/test_module1.py` shows all tests passed (the `live` test is skipped unless `RUN_LIVE=1` is set)

2. **CLI tool works with real Gemini:** `uv run ask.py "What is FinnacleDesk?" --as E012` prints a JSON response with a reply and usage showing real token counts > 0

3. **All checks pass:** `uv run check.py` shows PASS for every line, including the Gemini API check
