# Execution Plan: Module 5

## Files to change

1. **links.py** — Implement the four functions:
   - `sign()`: Create HMAC-SHA256 signature as 64-char hex string
   - `make_token()`: Build token string in format claim_id.decision.expiry.signature
   - `check_token()`: Validate token structure, signature, and expiry; return outcome tuple
   - `record_decision()`: Execute guarded UPDATE and return whether this was the first click

## Work order

Since all four functions are independent (no function calls another), I'll implement them in dependency order:

1. **Implement `sign()`** — The foundation that creates signatures
2. **Implement `make_token()`** — Uses `sign()` to build tokens
3. **Implement `check_token()`** — Uses `sign()` to verify tokens
4. **Implement `record_decision()`** — Independent database operation

## Tests to run

After implementation:
1. `uv run pytest tests/test_module5.py` — Verify all locked tests pass
2. `uv run pytest` — Ensure earlier modules still work
3. `uv run approvals.py list` — Confirm integration with approval system
4. `uv run approvals.py decide "<link>"` — Test decision recording (run twice to verify idempotency)
5. `uv run check.py` — Verify code quality

## What I will not do

- I will not change `approvals.py`, `approval_pages.py`, or `tests/test_module5.py` (given files)
- I will not add extra test files (the locked tests are sufficient)
- I will not create any web routes or UI (the pages already exist)
- I will not modify the token format or add extra validation beyond the requirements
- I will not change how the secret key is stored or loaded (approvals.py handles this)
