"""Module 5: signed Approve and Reject links, and "first click wins". Plain Python, no web code.

approvals.py (given) holds the secret key, stores each link's expiry and shows the pages;
it calls these four functions.

A token looks like:  EXP-0035.approve.1795755245.<signature>
  claim ID . decision (approve or reject) . expiry (seconds since 1970, UTC) . signature
The signature is HMAC-SHA256, written as 64 hexadecimal characters, made with the secret key
over the first three parts joined by dots ("EXP-0035.approve.1795755245").
"""

import hmac
import hashlib
import re
import sqlite3


def sign(payload: str, key: bytes) -> str:
    """The HMAC-SHA256 of payload (as UTF-8) with key, as 64 lower-case hexadecimal characters."""
    return hmac.new(key, payload.encode('utf-8'), hashlib.sha256).hexdigest()


def make_token(claim_id: str, decision: str, expires_at: int, key: bytes) -> str:
    """claim_id.decision.expires_at.signature, where the signature is sign() of the first three parts."""
    payload = f"{claim_id}.{decision}.{expires_at}"
    signature = sign(payload, key)
    return f"{payload}.{signature}"


def check_token(token: str, key: bytes, now: int) -> tuple[str, str, str]:
    """Check a token. Return (outcome, claim_id, decision).

    outcome is "invalid" (wrong form: claim IDs look like EXP-0035, the decision is approve or
    reject, the expiry is digits, the signature is 64 hex characters; or a signature that doesn't
    match), "expired" (now is at or after the expiry), or "ok". For "invalid", return "" for
    claim_id and decision. Compare signatures with hmac.compare_digest, never with ==, so the
    time taken doesn't reveal how many characters matched.
    """
    # Part A: Form validation
    parts = token.split(".")
    if len(parts) != 4:
        return ("invalid", "", "")
    
    claim_id, decision, expires_str, provided_sig = parts
    
    # Validate claim_id matches EXP-\d{4}
    if not re.fullmatch(r'EXP-\d{4}', claim_id):
        return ("invalid", "", "")
    
    # Validate decision is exactly "approve" or "reject"
    if decision not in ("approve", "reject"):
        return ("invalid", "", "")
    
    # Validate expires_str is all digits
    if not expires_str.isdigit():
        return ("invalid", "", "")
    
    # Validate provided_sig is exactly 64 hex characters
    if not re.fullmatch(r'[0-9a-f]{64}', provided_sig):
        return ("invalid", "", "")
    
    # Part B: Signature validation
    payload = f"{claim_id}.{decision}.{expires_str}"
    expected_sig = sign(payload, key)
    
    # Use timing-safe comparison to prevent attacks that measure comparison time
    if not hmac.compare_digest(expected_sig, provided_sig):
        return ("invalid", "", "")
    
    # Part C: Expiry validation
    expires_at = int(expires_str)
    if now >= expires_at:
        return ("expired", claim_id, decision)
    
    return ("ok", claim_id, decision)


def record_decision(conn: sqlite3.Connection, claim_id: str, new_status: str) -> bool:
    """Record the manager's decision only if the claim is still waiting. Return True if this click was first.

    Use one guarded UPDATE: set status to new_status and decided_by to 'manager' WHERE the claim_id
    matches AND status is still 'manager_review'. The row count says whether it changed a row:
    1 means this click was first; 0 means someone already decided, and nothing changes.
    Don't commit: approvals.py runs this inside its own transaction.
    """
    cursor = conn.execute(
        "UPDATE claims SET status = ?, decided_by = ? WHERE claim_id = ? AND status = ?",
        (new_status, "manager", claim_id, "manager_review")
    )
    return cursor.rowcount == 1
