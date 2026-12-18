# Code Generation Plan - Module 1

## Implementation Steps

### Step 1: Create the retry-decorated helper function
- [x] Define `_call_with_retry()` as an internal helper function inside `call_gemini()`
- [x] Apply the `@retry` decorator from tenacity with `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`
- [x] This helper will accept `message_text` and `system_instruction` parameters
- [x] It will create the Gemini client: `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] It will call `client.models.generate_content()` with:
  - `model=MODEL_NAME`
  - `contents=message_text`
  - `config=types.GenerateContentConfig(system_instruction=system_instruction)`
- [x] Return the response object

**Why a helper function:** The retry decorator needs to wrap just the API call itself. The outer `call_gemini()` function will measure total duration (including retries) and handle response processing.

---

### Step 2: Implement duration measurement in call_gemini()
- [x] Record the start time using `time.time()` at the beginning of the function
- [x] Call the helper function `_call_with_retry()` to get the response
- [x] Record the end time after the helper returns
- [x] Calculate `duration = end_time - start_time`

**Why:** Duration must include the time spent waiting between retries, so we measure around the entire retry process.

---

### Step 3: Extract response data
- [x] Get the reply text from `response.text`, or use empty string `""` if the response has no text attribute or it's None
- [x] Read token counts from `response.usage_metadata`:
  - `input_tokens = response.usage_metadata.prompt_token_count`
  - `output_tokens = response.usage_metadata.candidates_token_count`
  - `total_tokens = response.usage_metadata.total_token_count`

**Why:** These are the real token counts that Gemini charges for. LangSmith needs them to calculate cost.

---

### Step 4: Build and return the result dict
- [x] Create a dict with three keys:
  - `"reply"`: the extracted text (or empty string)
  - `"usage_metadata"`: a dict with `"input_tokens"`, `"output_tokens"`, `"total_tokens"`
  - `"duration"`: the calculated duration in seconds
- [x] Return this dict

**Why:** This structure matches what the tests expect and what LangSmith's `@traceable` decorator will record.

---

### Step 5: Handle retry exhaustion
- [x] Wrap the call to `_call_with_retry()` in a try-except block
- [x] Catch the tenacity `RetryError` exception (raised after 3 failed attempts)
- [x] In the except block, raise `GeminiAPIError("Failed after 3 attempts")`

**Why:** After 3 failures, tenacity raises RetryError. We convert it to our custom `GeminiAPIError` so the handler can display a friendly message to the employee.

---

## Technical Notes

**Retry behavior:** Tenacity's `wait_exponential(multiplier=1, min=1, max=4)` means:
- After 1st failure: wait 1 second (the minimum)
- After 2nd failure: wait 2 seconds (exponential growth)
- If more failures: wait 4 seconds max (capped at max)

**Error handling:** Any exception during the API call (network errors, timeouts, 503 overloads, etc.) will trigger a retry. After 3 attempts, tenacity gives up and raises `RetryError`, which we catch and convert to `GeminiAPIError`.

**Empty response text:** If `response.text` is missing or None, we return `""` rather than raising an error, because the API call itself succeeded—it just had no text to return.

---

## Verification

After implementing these steps, I will verify:
- The `@traceable` decorator line remains unchanged
- No logging or printing of the API key
- The function signature and docstring remain unchanged
- All imports are already present (no new imports needed)
