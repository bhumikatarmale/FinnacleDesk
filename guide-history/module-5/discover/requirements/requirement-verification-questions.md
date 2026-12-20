# Requirements Verification Questions: Module 5

## Question 1: Token structure validation
When checking a token, should we validate that the claim_id matches the pattern `EXP-\d+` exactly (as the docstring suggests), or should we accept any non-empty claim_id string?

Options:
A. Validate claim_id strictly as `EXP-\d+` (matches the test pattern and docstring example)
B. Accept any non-empty claim_id string
C. Validate claim_id as `[A-Z]+-\d+` (allows RC-, EXP-, etc.)
D. Other (please describe)

**Recommended:** A (The docstring example uses EXP-0035, and approvals.py also uses this pattern)

[Answer]: : A — Validate claim_id strictly as ^EXP-\d+$ (return ("invalid", "", "") otherwise). Sign the first three dot-joined parts (f"{claim_id}.{decision}.{expires_at}") as UTF-8 HMAC-SHA256 hex so changing any part breaks the signature

## Question 2: Token expiry boundary
The docstring says "now is at or after the expiry" means expired. This means a token expires when `now >= expires_at`. Should we interpret the expiry timestamp as the last valid second (inclusive), or the first invalid second (exclusive)?

Options:
A. `now >= expires_at` means expired (expires_at is the first invalid second)
B. `now > expires_at` means expired (expires_at is the last valid second)
C. Follow whatever the test expects
D. Other (please describe)

**Recommended:** A (The docstring says "at or after", and the test checks both `NOW - 1` and `NOW` as expiry values)

[Answer]:  A — now >= expires_at is expired, returning ("expired", claim_id, decision).

## Question 3: Signature comparison timing
The rules say to use `hmac.compare_digest` to prevent timing attacks. Should we also use constant-time comparison for other token parts (claim_id, decision, expiry)?

Options:
A. Use `hmac.compare_digest` only for the signature (as stated in the rules)
B. Use constant-time comparison for all token parts
C. Use regular string comparison for non-signature parts after validating the signature
D. Other (please describe)

**Recommended:** A (The rules specifically mention using it for signatures, and normal comparison is fine for the other parts once the signature is verified)

[Answer]:  A — Check the signature is 64 lowercase hex characters (^[0-9a-f]{64}$), then compare signatures with hmac.compare_digest (never ==) so timing doesn't leak information.

## Question 4: Error precedence
If a token is both malformed (invalid structure) and expired, what should we return?

Options:
A. Return "invalid" (structural checks happen first)
B. Return "expired" (time checks happen first)
C. It doesn't matter, both are refusals
D. Other (please describe)

**Recommended:** A (Check structure and signature first, then check expiry; don't waste time parsing expiry from an invalid token)

[Answer]: : A — Check structure and signature BEFORE checking expiry so "invalid" always beats "expired", returning ("invalid", "", "").

## Question 5: Empty or whitespace tokens
Should `check_token` handle empty strings, None, or whitespace-only tokens gracefully?

Options:
A. Return ("invalid", "", "") for any empty/whitespace input
B. Let the parsing fail naturally and catch the exception
C. Assume approvals.py always passes valid non-empty strings
D. Other (please describe)

**Recommended:** A (The test includes an empty string case, and defensive programming suggests handling this gracefully)

[Answer]:  A — Return ("invalid", "", "") for empty, None, or whitespace-containing tokens. Also require decision in {"approve", "reject"} and expiry digits-only (^\d+$)

## Question 6: Database transaction handling in record_decision
The docstring says "Don't commit: approvals.py runs this inside its own transaction." Should `record_decision` catch exceptions, or let them propagate to the caller?

Options:
A. Let exceptions propagate (the caller manages the transaction and rollback)
B. Catch SQLite exceptions and return False
C. Catch SQLite exceptions and re-raise them
D. Other (please describe)

**Recommended:** A (The function doesn't commit, so it shouldn't decide what happens on error either; that's the caller's job)

[Answer]:  A — Let exceptions propagate and never call conn.commit() inside record_decision() (approvals.py owns the transaction). Run one guarded UPDATE: UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review' with NO separate SELECT first, and return cur.rowcount == 1. Keep data/approval.key private (never print, log, or commit it), and no extra test files are needed beyond tests/test_module5.py.

---

## Assumptions

1. **Python environment:** Python 3.10+ with hmac, hashlib, and sqlite3 from the standard library
2. **Token format is strict:** claim_id.decision.expires_at.signature, exactly 4 parts separated by dots
3. **Signature is lowercase hex:** 64 characters, all in [0-9a-f]
4. **Decision values:** Only "approve" and "reject" are valid
5. **Expiry timestamp:** Integer, Unix timestamp (seconds since 1970-01-01 UTC)
6. **Database schema:** The claims table has columns claim_id (TEXT), status (TEXT), decided_by (TEXT) as shown in the test
7. **Race condition handling:** The guarded UPDATE with WHERE status='manager_review' is sufficient; SQLite's transaction isolation handles concurrent clicks
8. **Key is bytes:** The key parameter is always bytes, never str
