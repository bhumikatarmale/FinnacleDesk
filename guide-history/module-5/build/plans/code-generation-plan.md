# Code Generation Plan: Module 5

## Implementation Steps

### Step 1: Implement `sign()` function
- [x] Import `hmac` and `hashlib` modules at the top of links.py
- [x] Encode the payload string to UTF-8 bytes
- [x] Create HMAC-SHA256 digest using `hmac.new(key, payload_bytes, hashlib.sha256)`
- [x] Convert digest to hexadecimal string using `.hexdigest()`
- [x] Return the 64-character lowercase hex string

### Step 2: Implement `make_token()` function
- [x] Build the payload by joining claim_id, decision, and expires_at with dots: `f"{claim_id}.{decision}.{expires_at}"`
- [x] Call `sign()` with the payload and key to get the signature
- [x] Return the complete token: `f"{payload}.{signature}"`

### Step 3: Implement `check_token()` function
- [x] Handle empty/None tokens: return `("invalid", "", "")`
- [x] Split token by dots and verify exactly 4 parts
- [x] Extract claim_id, decision, expiry_str, and provided_signature from parts
- [x] Validate claim_id matches regex `^EXP-\d+$` using `re.match()`
- [x] Validate decision is in `{"approve", "reject"}`
- [x] Validate expiry_str matches regex `^\d+$` and convert to int
- [x] Validate provided_signature matches regex `^[0-9a-f]{64}$`
- [x] Compute expected signature by calling `sign()` on first three parts joined by dots
- [x] Compare signatures using `hmac.compare_digest()` (never `==`)
- [x] If signature invalid, return `("invalid", "", "")`
- [x] Check expiry: if `now >= expiry`, return `("expired", claim_id, decision)`
- [x] Otherwise return `("ok", claim_id, decision)`

### Step 4: Implement `record_decision()` function
- [x] Execute UPDATE query: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
- [x] Pass parameters: `(new_status, claim_id)`
- [x] Get the cursor result
- [x] Check `cursor.rowcount`: return `True` if 1, `False` if 0
- [x] Do not call `conn.commit()` (caller owns transaction)

### Step 5: Run tests
- [x] Run `uv run pytest tests/test_module5.py` and verify all tests pass
- [x] Run `uv run pytest` and verify all earlier module tests still pass
- [x] Run `uv run check.py` and verify no issues

### Step 6: Integration testing
- [x] Run `uv run approvals.py list` and confirm a waiting claim appears with links
- [x] Copy one Approve link from the output
- [x] Run `uv run approvals.py decide "<link>"` and verify "Decision recorded: approved"
- [x] Run the same command again and verify "Decision already recorded"
