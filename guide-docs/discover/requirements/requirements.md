# Requirements — Module 5: Signed Links and First-Click-Wins

## Goal

Fill in four functions in `links.py` so the manager can decide claims using cryptographically signed Approve and Reject links, where links cannot be forged and only the first click counts.

## Functional Requirements

### FR1: Generate HMAC-SHA256 signatures
`sign(payload, key)` creates a signature using HMAC-SHA256 over the payload string with the given key, returning exactly 64 lowercase hexadecimal characters.

**Test:** The test `test_the_signature_is_hmac_sha256_in_hex()` calls `sign("EXP-0035.approve.1800172800", KEY)` and expects `"c4cc7040613084bd8ff103de8d4a19e38484fc1427fd9ca78c7308e21764bf9c"`. Different payloads or keys produce different signatures.

### FR2: Create signed tokens
`make_token(claim_id, decision, expires_at, key)` assembles a token in the form `claim_id.decision.expires_at.signature`, where the signature is the HMAC-SHA256 (from `sign()`) of the first three parts joined by dots.

**Test:** The test `test_a_good_link_works()` calls `make_token("EXP-0035", "approve", LATER, KEY)` and verifies the result starts with `"EXP-0035.approve."`, has exactly three dots, and passes `check_token()`.

### FR3: Validate tokens
`check_token(token, key, now)` validates a token's form, signature, and expiry, returning a tuple `(outcome, claim_id, decision)`:
- **Form validation:** claim_id matches `EXP-\d{4}`, decision is `approve` or `reject`, expires_at is digits, signature is 64 hex characters
- **Signature validation:** recompute the signature and compare using `hmac.compare_digest()` (never `==`)
- **Time validation:** check if `now >= expires_at`

Returns:
- `("ok", claim_id, decision)` if all checks pass
- `("invalid", "", "")` if form or signature is wrong
- `("expired", claim_id, decision)` if valid but past expiry

**Test:** `test_a_good_link_works()` expects `("ok", "EXP-0035", "approve")` for a valid token. `test_a_changed_letter_is_refused()` expects `("invalid", "", "")` for any altered token. `test_an_expired_link_is_refused()` expects `("expired", "EXP-0035", "reject")` for a token where `now >= expires_at`.

### FR4: Record decisions atomically
`record_decision(conn, claim_id, new_status)` updates the claim's status and sets `decided_by` to `'manager'` only if the claim's current status is `'manager_review'`. Returns `True` if the update changed a row (this click was first), `False` if no row changed (already decided).

**Test:** `test_the_first_click_records_the_decision()` expects `True` and status `'approved'`. `test_a_second_click_changes_nothing()` expects the second call to return `False` and leave status unchanged. `test_a_claim_that_is_not_waiting_is_never_changed()` expects `False` when status is not `'manager_review'`.

## Guardrails

### GR1: Links cannot be forged
Any change to a token's claim_id, decision, or expiry breaks the signature. The signature check uses `hmac.compare_digest()` to prevent timing attacks that could reveal partial signature matches.

**Enforcement:** `check_token()` recomputes the signature from the token's first three parts and compares it with the fourth part using `hmac.compare_digest()`. If they don't match, return `("invalid", "", "")`.

**Test:** `test_a_changed_letter_is_refused()` changes one character in various parts of the token and expects all to return `("invalid", "", "")`.

### GR2: Only the first decision is recorded
Two concurrent clicks on different decisions (Approve then Reject, or vice versa) result in only one decision being recorded. The second click's UPDATE finds the status has already changed and affects zero rows.

**Enforcement:** `record_decision()` uses a single UPDATE statement with `WHERE claim_id = ? AND status = 'manager_review'`. The row count tells whether the status was still `'manager_review'`. The caller (`approvals.py`) runs this inside a transaction that starts with `BEGIN IMMEDIATE`, which locks the database for writing.

**Test:** `test_a_second_click_changes_nothing()` calls `record_decision()` twice with different statuses and verifies only the first call returns `True` and only the first decision is stored.

### GR3: Keys and secrets stay private
The secret key in `data/approval.key` is never printed, logged, or committed. The file is already in `.gitignore` and created with owner-only permissions (mode 0o600).

**Enforcement:** None of the four functions in `links.py` print or log anything. The key is passed as a parameter and used only for HMAC operations.

**Test:** Manual check that no code logs or prints the key. Verify `data/approval.key` is in `.gitignore`.

## How requirements will be tested

1. **Unit tests:** `uv run pytest tests/test_module5.py` must pass all tests for the four functions.
2. **Integration test:** `uv run approvals.py list` shows waiting claims with links, and `uv run approvals.py decide "<link>"` records the decision on the first click and refuses the second.
3. **Full test suite:** `uv run pytest` passes all tests from earlier modules (no regressions).
4. **Code quality:** `uv run check.py` passes (no style or type errors).
