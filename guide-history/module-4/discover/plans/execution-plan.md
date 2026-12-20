# Execution Plan: Module 4 — decide_claim()

## What will change

**One file changes:**
- `claim_rules.py`: Fill in the `decide_claim()` function body (currently raises NotImplementedError).

**No files added.** The tests, claims_store, claim_decision, and all supporting files are given and working.

## Implementation order

### 1. Implement decide_claim() in claim_rules.py

The function takes four arguments (claim dict, rules dict, earlier_claims list, today date) and returns a dict with decision, decided_by, and checks.

**Steps inside the function:**
1. Parse the expense_date string to a date using `date.fromisoformat()`.
2. Build a set of (normalized_vendor, expense_date) pairs from earlier_claims for fast duplicate lookup.
3. Run FIN-001 check: look up the grade's meal limit and compare the amount.
4. Run FIN-003 check: calculate age in days and compare to max_age_days.
5. Run FIN-008 check: normalize the claim's vendor and check if (normalized_vendor, expense_date) is in the set.
6. Determine decision and decided_by based on which checks passed.
7. Return the result dict.

### 2. Run tests

After implementing:
- `uv run pytest tests/test_module4.py` — all 11 tests must pass.
- `uv run pytest` — regression check: earlier module tests still pass.
- `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` — integration test, should return "Approved automatically (AUTO-001)".
- `uv run check.py` — linting and type checking, all lines must pass.

## What will not change

- `tests/test_module4.py` is locked: no changes.
- `claim_decision.py`, `claims_store.py`, `receipt_reader.py`, `receipt_flow.py`, `handler.py` are given: no changes.
- No new test files unless I discover a gap (not expected based on the 11 existing tests).
- No changes to the rule card CSV or any data files.

## Validation

Success is when all four commands in the success criteria print PASS or the expected approval message.
