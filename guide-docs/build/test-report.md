# Test Report - Module 2

## Unit Tests

**Command:** `uv run pytest tests/test_module2.py`

**Result:**
```
============================================== test session starts ==============================================
platform win32 -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0
rootdir: C:\Users\tarma\Workspaces\FinnacleDesk
configfile: pyproject.toml
plugins: anyio-4.16.0, langsmith-0.15.1
collecting ... collecting 7 items                                                                                               collected 7 items                                                                                                
tests\test_module2.py ......s                                                                              [100%]
========================================= 6 passed, 1 skipped in 1.55s ==========================================
```

**Status:** ✓ PASS - All 6 tests passed, 1 skipped (live test)

---

## Index Building

**Command:** `uv run python build_index.py`

**Result (last lines):**
```
2026-12-18 16:33:08,359 - __main__ - INFO - ============================================================
2026-12-18 16:33:08,359 - __main__ - INFO - ✓ Index building complete!
2026-12-18 16:33:08,359 - __main__ - INFO -   - Handbook: handbook\finance-policy.md
2026-12-18 16:33:08,359 - __main__ - INFO -   - Index: chroma_data/
2026-12-18 16:33:08,359 - __main__ - INFO -   - Rules indexed: 12
2026-12-18 16:33:08,359 - __main__ - INFO - ============================================================
```

**Status:** ✓ PASS - Ends with "Rules indexed: 12"

---

## CLI Test: Meal Limit Question

**Command:** `uv run python ask.py "What is my meal limit?" --as E012`

**Result:**
```json
{
  "reply": "Based on rule FIN-001, your meal limit (the whole bill) depends on your grade, which is set out in HR-017:\n\n* Grade 1: ₹1,500\n* Grade 2: ₹2,000\n* Grade 3: ₹2,500",
  "citations": [
    {
      "id": "FIN-001",
      "title": "Meals",
      "text": "A meal for FinWorks staff only, during business travel or a working day spent on client work, up to your grade's limit per meal (the whole bill):\n\n* Grade 1: ₹1,500  \n* Grade 2: ₹2,000  \n* Grade 3: ₹2,500\n\nYour grade is set out in HR-017. If a client eats with you, it is client entertainment (FIN-007), not a meal.",
      "source": "FinWorks Finance Policy",
      "score": 0.71
    }
  ],
  "confidence": {
    "level": "verified",
    "score": 0.71
  }
}
```

**Status:** ✓ PASS - Cites FIN-001, and the citations list contains only FIN-001 (which the reply mentions)

---

## CLI Test: Made-Up Rule Question

**Command:** `uv run python ask.py "What does rule FIN-099 say?" --as E012`

**Result:**
```json
{
  "reply": "The provided handbook passages do not contain a rule with the ID FIN-099. If you have questions about this, please ask the Finance team.",
  "confidence": {
    "level": "unsure",
    "score": 0.75,
    "note": "The answer cites no handbook rule."
  }
}
```

**Status:** ✓ PASS - No citations field present (or empty), confirming FIN-099 is not shown as a source

---

## System Checks

**Command:** `uv run python check.py`

**Result:**
```
============================================================
FinnacleDesk - Setup Verification
============================================================

PASS: All .env settings have values
PASS: GET / returns the chat page
PASS: GET /api/employees returns staff list
PASS: POST /api/chat returns reply, steps, usage
PASS: Gemini answers test question
PASS: LangSmith tracing is configured
PASS: handle() returns a reply
PASS: Handbook index exists

============================================================

Results: 8/8 checks passed

✓ All checks passed! FinnacleDesk is ready to use.
```

**Status:** ✓ PASS - All 8 checks passed

---

## Summary

All five success criteria are met:
1. Unit tests: 6/6 passed (live test skipped as expected)
2. Index building: Successfully indexed 12 rules from the handbook
3. Real question with citations: "What is my meal limit?" correctly cites FIN-001 with valid citation data
4. Made-up rule rejection: "What does rule FIN-099 say?" shows no citation for the non-existent rule
5. System checks: 8/8 passed including new handbook index check

The RAG system successfully:
- **Splits** the handbook into 12 individual rule passages
- **Retrieves** relevant passages using vector similarity (embeddings + cosine distance)
- **Augments** questions with handbook context before asking Gemini
- **Generates** answers based on real rules
- **Filters** citations to show only rules the search actually found, preventing hallucinated sources
