# Test Report - Module 1

## Unit Tests

**Command:** `uv run pytest tests/test_module1.py`

**Result:**
```
====================================================== test session starts ======================================================
platform win32 -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0
rootdir: C:\Users\tarma\Workspaces\FinnacleDesk
configfile: pyproject.toml
plugins: anyio-4.16.0, langsmith-0.15.1
collecting ... collected 7 items                                                                                                                
tests\test_module1.py ......s                                                                                              [100%]
================================================= 6 passed, 1 skipped in 4.50s ==================================================
```

**Status:** ✓ PASS - All 6 tests passed, 1 skipped (live test)

---

## CLI Test with Real Gemini

**Command:** `uv run python ask.py "What is FinnacleDesk?" --as E012`

**Result:**
```json
{
  "reply": "I am FinnacleDesk, the FinWorks employee service desk assistant. I am here to help you with HR, IT, and internal support queries. How can I assist you today?",
  "steps": [
    {
      "kind": "ai",
      "title": "Asked Gemini",
      "seconds": 1.84,
      "tokens": 81
    }
  ],
  "usage": {
    "ai_calls": 1,
    "input_tokens": 44,
    "output_tokens": 37,
    "total_tokens": 81,
    "seconds": 1.84
  }
}
```

**Status:** ✓ PASS - Reply received with real token counts (input: 44, output: 37, total: 81)

---

## System Checks

**Command:** `uv run python check.py`

**Result:**
```
============================================================
FinnacleDesk Module 1 - Setup Verification
============================================================

PASS: All .env settings have values
PASS: GET / returns the chat page
PASS: GET /api/employees returns staff list
PASS: POST /api/chat returns reply, steps, usage
PASS: Gemini answers test question
PASS: LangSmith tracing is configured
PASS: handle() returns a reply

============================================================

Results: 7/7 checks passed

✓ All checks passed! FinnacleDesk is ready to use.
```

**Status:** ✓ PASS - All 7 checks passed

---

## Summary

All three success criteria are met:
1. Unit tests: 6/6 passed (live test skipped as expected)
2. CLI with real Gemini: working, returns real token counts
3. System checks: 7/7 passed

The `call_gemini()` function successfully:
- Sends questions to Gemini with system instructions
- Returns the answer text with real token counts (never estimated)
- Retries up to 3 times on failures with exponential backoff
- Measures total duration including retries
- Raises GeminiAPIError after 3 failed attempts
