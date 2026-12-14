# Code Generation Plan — Module 5

## Steps

### Step 1: Import required modules
- [x] Add `import hmac` and `import hashlib` at the top of `links.py`
- [x] Add `import re` for pattern matching claim IDs
- [x] Verify imports don't break existing code structure

**Why this order:** `sign()` is the foundation; `make_token()` and `check_token()` both need it.

### Step 2: Implement `sign()` function
- [x] Use `hmac.new(key, payload.encode('utf-8'), hashlib.sha256)` to create HMAC
- [x] Call `.hexdigest()` to get the 64-character lowercase hex string
- [x] Remove the `raise NotImplementedError()` line
- [x] Return the signature string

**Why this order:** `sign()` is the foundation; `make_token()` and `check_token()` both need it.

### Step 3: Implement `make_token()` function
- [x] Build the payload string as `f"{claim_id}.{decision}.{expires_at}"`
- [x] Call `sign(payload, key)` to get the signature
- [x] Return `f"{payload}.{signature}"`
- [x] Remove the `raise NotImplementedError()` line

**Why this order:** `make_token()` is simpler than `check_token()` and lets us test token creation before validation.

### Step 4: Implement `check_token()` function — Part A: Form validation
- [x] Split the token by dots: `parts = token.split(".")`
- [x] Check there are exactly 4 parts; if not, return `("invalid", "", "")`
- [x] Extract: `claim_id, decision, expires_str, provided_sig = parts`
- [x] Validate claim_id matches pattern `EXP-\d{4}` using `re.fullmatch(r'EXP-\d{4}', claim_id)`
- [x] Validate decision is exactly `"approve"` or `"reject"`
- [x] Validate expires_str is all digits using `.isdigit()`
- [x] Validate provided_sig is exactly 64 hex characters using `re.fullmatch(r'[0-9a-f]{64}', provided_sig)`
- [x] If any validation fails, return `("invalid", "", "")`

**Why this order:** Cheap checks first, before expensive cryptographic operations.

### Step 5: Implement `check_token()` function — Part B: Signature validation
- [x] Build the payload: `payload = f"{claim_id}.{decision}.{expires_str}"`
- [x] Compute expected signature: `expected_sig = sign(payload, key)`
- [x] Compare using `hmac.compare_digest(expected_sig, provided_sig)` (never `==`)
- [x] If signatures don't match, return `("invalid", "", "")`

**Why timing-safe comparison:** An attacker trying to forge a signature shouldn't learn how many characters matched by measuring how long the comparison takes. `hmac.compare_digest()` takes constant time regardless of where the difference is.

### Step 6: Implement `check_token()` function — Part C: Expiry validation
- [x] Convert expires_str to int: `expires_at = int(expires_str)`
- [x] Compare `now >= expires_at`
- [x] If expired, return `("expired", claim_id, decision)`
- [x] If all checks pass, return `("ok", claim_id, decision)`
- [x] Remove the `raise NotImplementedError()` line

**Why this order:** Check expiry last, after confirming the token is genuine. This prevents an attacker from learning whether a forged token's timestamp would have been valid.

### Step 7: Implement `record_decision()` function
- [x] Execute: `cursor = conn.execute("UPDATE claims SET status = ?, decided_by = ? WHERE claim_id = ? AND status = ?", (new_status, "manager", claim_id, "manager_review"))`
- [x] Get row count: `first = cursor.rowcount == 1`
- [x] Return `first` (True if one row updated, False if zero rows)
- [x] Remove the `raise NotImplementedError()` line

**Why a guarded UPDATE:** The WHERE clause includes `status = 'manager_review'`, so the UPDATE only succeeds if the claim is still waiting. If another click already changed the status, this UPDATE finds zero rows and returns False. The caller wraps this in `BEGIN IMMEDIATE`, so only one transaction at a time can execute the UPDATE.

### Step 8: Run tests and verify
- [x] Run `uv run pytest tests/test_module5.py -v` and confirm all tests pass
- [x] Run `uv run pytest` and confirm no regressions
- [x] Run `uv run check.py` and confirm all style/type checks pass

### Step 9: Integration testing
- [x] Run `uv run approvals.py list` to verify waiting claims show with links
- [x] Copy an Approve link from the output
- [x] Run `uv run approvals.py decide "<link>"` and verify "Decision recorded: approved"
- [x] Run the same command again and verify "Decision already recorded"

### Step 10: Final verification
- [x] Confirm only `links.py` was changed
- [x] Verify all success criteria are met with real output
- [x] Write test report with quoted outputs
