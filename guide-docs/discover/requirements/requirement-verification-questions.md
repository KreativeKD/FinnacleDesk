# Requirements Verification Questions — Module 5

## 1. Token structure validation order

The `check_token()` function must validate several aspects: form (claim ID pattern, decision keyword, expiry digits, signature hex), signature correctness, and time expiry. Which order should these checks happen?

A. Check form → check expiry time → verify signature  
B. Check form → verify signature → check expiry time ✓ **Recommended**  
C. Verify signature → check form → check expiry time  
D. Check expiry time first, then form and signature  
E. Other (please describe)

**Why B:** We validate the structure first (cheapest), then cryptographic signature (expensive but more secure to do before timing checks), then time. This prevents timing attacks where an attacker learns whether a malformed token's timestamp would have been valid.

[Answer]:B
B
---

## 2. Claim ID validation pattern

The tests show claim IDs like "EXP-0035". How strict should the validation be?

A. Any string with "EXP-" followed by digits (e.g., "EXP-1", "EXP-00000035")  
B. Exactly "EXP-" followed by exactly four digits (e.g., "EXP-0035") ✓ **Recommended**  
C. "EXP-" followed by one to twelve digits  
D. No validation needed; trust whatever is in the token  
E. Other (please describe)

**Why B:** The existing code in `claims_store.py` generates claim IDs as `f"EXP-{number:04d}"`, so they always have exactly four digits. Matching this pattern exactly prevents accepting malformed IDs.

[Answer]:B
B
---

## 3. Signature comparison timing

The rules say to use `hmac.compare_digest()` instead of `==` to prevent timing attacks. Should this apply only to the final signature check, or to other string comparisons too?

A. Only for the signature itself; use `==` for decision and claim_id comparisons ✓ **Recommended**  
B. Use `hmac.compare_digest()` for all string comparisons in check_token()  
C. Use timing-safe comparison for signature and decision, regular for claim_id  
D. Use timing-safe comparison for everything except expiry integers  
E. Other (please describe)

**Why A:** The secret is in the signature, not in the claim ID or decision word. Using constant-time comparison everywhere would add overhead without security benefit, since claim IDs and decisions are not secret.

[Answer]:A
A
---

## 4. Handling expired tokens

When a token is expired but otherwise valid (correct form, correct signature), what should `check_token()` return?

A. `("expired", claim_id, decision)` with the extracted claim_id and decision ✓ **Recommended**  
B. `("expired", "", "")` treating it like invalid  
C. `("ok", claim_id, decision)` and let the caller check expiry  
D. Raise an exception  
E. Other (please describe)

**Why A:** The test shows `check_token(make_token("EXP-0035", "reject", NOW - 1, KEY), KEY, NOW) == ("expired", "EXP-0035", "reject")`, so the function extracts and returns the claim_id and decision even when expired. This allows the caller to show a helpful message about which claim's link expired.

[Answer]:A
A
---

## 5. Database transaction safety

The `record_decision()` function runs inside a transaction managed by `approvals.py`. Should it handle any database errors itself?

A. Let all exceptions propagate; the caller handles rollback ✓ **Recommended**  
B. Catch and log database errors, return False  
C. Catch errors and rollback the transaction before raising  
D. Wrap the UPDATE in a try-finally to ensure clean state  
E. Other (please describe)

**Why A:** The docstring says "Don't commit: approvals.py runs this inside its own transaction." The caller (`decide()` in `approvals.py`) already has a try-except that rolls back on any exception. Adding error handling here would duplicate that logic and potentially hide failures that the caller needs to see.

[Answer]:A
A
---

## 6. Concurrency in record_decision

The requirement says "first click wins" must work even if two clicks arrive at the same moment. The recommended approach is one UPDATE with `WHERE status = 'manager_review'`. Should we add any database locking?

A. No additional locking; the WHERE clause is sufficient ✓ **Recommended**  
B. Use `BEGIN IMMEDIATE` to lock the database  
C. Use `SELECT ... FOR UPDATE` before the UPDATE  
D. Add a UNIQUE constraint to prevent duplicate decisions  
E. Other (please describe)

**Why A:** The caller already uses `BEGIN IMMEDIATE` (see `approvals.py` line 184), which locks the database for writing. The guarded UPDATE's WHERE clause will ensure only one of the concurrent transactions sees `status = 'manager_review'` and succeeds; the other gets rowcount = 0.

[Answer]:D
D
---

## Assumptions

1. The secret key in `data/approval.key` is exactly 32 bytes (the code in `approvals.py` creates it this way).
2. Expiry timestamps are non-negative integers (seconds since Unix epoch).
3. The signature must be exactly 64 lowercase hexadecimal characters.
4. A token with extra dots or missing parts is invalid.
5. The decision must be exactly "approve" or "reject" (lowercase, no variations).
6. If `check_token()` returns "invalid", the caller should not need the claim_id or decision, so returning empty strings is acceptable.
