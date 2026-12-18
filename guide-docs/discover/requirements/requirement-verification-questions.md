# Requirements Verification Questions - Module 1

## Question 1: Response Text Handling
When Gemini returns a response, should we handle cases where the response has no text (empty answer)?

A. Return an empty string "" as the reply field (recommended)  
B. Return a default message like "No response from AI"  
C. Raise an error  
D. Other (please describe)

**Recommended:** A  
**Why:** The docstring specifies `reply: the answer's text ("" if there is none)`, so an empty string matches the specification.

[Answer]: D (Raise an error after retrying 3 times )

---

## Question 2: Error Types to Retry
When a call to Gemini fails, which types of errors should trigger a retry?

A. All exceptions (recommended)  
B. Only network/connection errors (like timeout, connection refused)  
C. Only HTTP 5xx errors (server-side issues like 503 overload)  
D. Other (please describe)

**Recommended:** A  
**Why:** The tests show `RuntimeError("503 The model is overloaded")` being retried, and real API calls can fail for various reasons (network, rate limits, server issues). Catching all exceptions and retrying is safest for reliability.

[Answer]:A

---

## Question 3: Duration Measurement
Should the duration include the time spent waiting between retries?

A. Yes, include all time from start to finish (recommended)  
B. No, only count the actual API call time  
C. Other (please describe)

**Recommended:** A  
**Why:** From the user's perspective, the total time taken (including retries) is what matters for understanding system responsiveness.

[Answer]:A

---

## Question 4: GeminiAPIError Message
When all 3 attempts fail, what message should the GeminiAPIError contain?

A. "Failed after 3 attempts" (simple, as requested in rules)  
B. Include the last error message from Gemini  
C. Include retry count and timing details  
D. Other (please describe)

**Recommended:** A  
**Why:** The rules specify "raise `GeminiAPIError` with a short message." The handler already converts this to a user-friendly message, so the error just needs to signal the failure.

[Answer]:A

---

## Assumptions

1. **Tenacity decorator placement:** I'll apply the tenacity `@retry` decorator to an internal helper function that makes the actual API call, so the duration measurement can wrap the entire retry process.

2. **Response structure:** The Gemini API's `usage_metadata` object has attributes `prompt_token_count`, `candidates_token_count`, and `total_token_count` as documented in the rules.

3. **API key validation:** We won't validate that the API key exists before calling—if it's missing, the API call will fail and be handled like any other error.

4. **Text extraction:** The response object has a `.text` attribute that contains the answer text (as shown in the test's FakeClient).

5. **LangSmith tracing:** The existing `@traceable` decorator will automatically capture the returned dict's `usage_metadata` field for cost tracking—we don't need to do anything special beyond returning the right structure.
