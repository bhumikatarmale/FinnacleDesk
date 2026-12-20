# Requirements: Module 5 — Signed approval links

## Goal
Implement four functions in `links.py` that create and verify HMAC-signed approval links, ensuring links cannot be forged and decisions are recorded exactly once even when clicked simultaneously.

## Functional Requirements

### FR1: Sign a payload with HMAC-SHA256
`sign(payload: str, key: bytes) -> str` returns the HMAC-SHA256 signature of the payload (UTF-8 encoded) using the given key, formatted as 64 lowercase hexadecimal characters.

**Test:** `sign("EXP-0035.approve.1800172800", KEY)` returns `"c4cc7040613084bd8ff103de8d4a19e38484fc1427fd9ca78c7308e21764bf9c"`. Different payloads or keys produce different signatures. All characters are in [0-9a-f].

### FR2: Create a signed token
`make_token(claim_id: str, decision: str, expires_at: int, key: bytes) -> str` returns a token in the format `claim_id.decision.expires_at.signature`, where the signature is `sign()` of the first three parts joined by dots.

**Test:** `make_token("EXP-0035", "approve", LATER, KEY)` returns a string starting with `"EXP-0035.approve."` and containing exactly 3 dots. Passing this token to `check_token` returns `("ok", "EXP-0035", "approve")`.

### FR3: Validate token structure and signature
`check_token(token: str, key: bytes, now: int) -> tuple[str, str, str]` returns `(outcome, claim_id, decision)` after checking:
- Structure: exactly 4 dot-separated parts
- claim_id matches `^EXP-\d+$`
- decision is `"approve"` or `"reject"`
- expiry matches `^\d+$` (digits only)
- signature matches `^[0-9a-f]{64}$`
- signature is correct (using `hmac.compare_digest`, never `==`)
- token is not expired (`now < expires_at`)

Returns `("invalid", "", "")` if structure or signature fails, `("expired", claim_id, decision)` if expired, or `("ok", claim_id, decision)` if valid. Check structure and signature before checking expiry.

**Test:** Changing any character in a valid token returns `("invalid", "", "")`. A token signed with a different key returns `("invalid", "", "")`. Malformed tokens (empty string, wrong number of parts, bad formats) return `("invalid", "", "")`. A token where `now >= expires_at` returns `("expired", claim_id, decision)`.

### FR4: Record decision atomically
`record_decision(conn: sqlite3.Connection, claim_id: str, new_status: str) -> bool` runs one guarded UPDATE:
```sql
UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'
```
Returns `True` if the row count is 1 (this click was first), `False` if 0 (someone already decided). Never commits; the caller manages the transaction.

**Test:** First call returns `True` and sets status to `new_status`. Second call with any `new_status` returns `False` and changes nothing. A claim not in `manager_review` status returns `False` and changes nothing.

## Guardrails

**G1: Timing attacks are prevented**  
Signature comparison uses `hmac.compare_digest` to ensure the time taken does not reveal how much of a forged signature was correct. This is enforced in `check_token`.

**G2: Concurrent decisions are handled safely**  
Two clicks arriving at the same moment do not both succeed. The WHERE clause `status = 'manager_review'` in the UPDATE means only the first click changes the row; the second finds nothing to update. This is enforced in `record_decision` by using one guarded UPDATE with no separate SELECT.

**G3: The secret key is never exposed**  
The key in `data/approval.key` is never printed, logged, or committed. Code receives it as a parameter and uses it only for signing and verification. This is enforced by never calling `print()` or `logger` with the key, and `.gitignore` already excludes `data/approval.key`.

**G4: Only well-formed tokens are processed**  
Tokens with the wrong structure, invalid claim IDs (not `EXP-\d+`), invalid decisions (not approve/reject), non-numeric expiry, or non-hex signatures are refused with `("invalid", "", "")` before any cryptographic work. This is enforced in `check_token` by validating structure first.

## How requirements are tested

- **FR1, FR2, FR3:** `uv run pytest tests/test_module5.py` runs locked tests that check signature correctness, token format, structure validation, signature verification, expiry handling, and refusal of altered or malformed tokens.
- **FR4:** The locked test creates a mock database, records a decision, and verifies the status changes on the first call and nothing changes on the second call.
- **Integration:** `uv run approvals.py list` shows waiting claims with links. `uv run approvals.py decide "<link>"` prints "Decision recorded: approved" on the first click and "Decision already recorded" on the second.
- **Code quality:** `uv run check.py` verifies no key is printed, logged, or committed.
