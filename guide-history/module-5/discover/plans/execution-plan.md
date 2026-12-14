# Execution Plan — Module 5

## Files to change

### 1. `links.py` (modify)
Fill in the four empty functions:
- `sign()`: compute HMAC-SHA256 signature
- `make_token()`: assemble the four-part token
- `check_token()`: validate form, signature, and expiry
- `record_decision()`: atomic UPDATE with guarded WHERE clause

This is the only file that changes.

## Tests to run

### 1. Module 5 unit tests
`uv run pytest tests/test_module5.py` — tests all four functions in isolation with known inputs and keys.

### 2. Full test suite
`uv run pytest` — ensures no regressions in earlier modules.

### 3. Terminal integration test
- `uv run approvals.py list` — shows waiting claims with Approve and Reject links
- `uv run approvals.py decide "<approve_link>"` — records the first decision
- Same command again — prints "Decision already recorded"

### 4. Code quality
`uv run check.py` — style and type checks pass.

### 5. Manual route test
Test through the web UI by starting the server (`uv run chat.py`) and visiting:
- `http://127.0.0.1:8000/manager` — view waiting claims with links
- Click an Approve or Reject link — see the confirm page
- Press Confirm — decision is recorded
- Refresh or click the link again — see "Decision already recorded"

## What will NOT be done

- No changes to `approvals.py`, `approval_pages.py`, or `tests/test_module5.py` (all given and locked)
- No new web routes or pages (the manager UI already exists)
- No changes to the database schema (the `claims` table and transaction logic already work)
- No logging or key management changes (key creation and storage are already handled in `approvals.py`)
- No changes to link expiry logic (48-hour expiry is set in `approvals.py`)

## Order of work

1. Implement `sign()` — the simplest function, just HMAC-SHA256
2. Implement `make_token()` — calls `sign()` to assemble the token
3. Implement `check_token()` — most complex, needs form validation, signature check, time check
4. Implement `record_decision()` — single SQL UPDATE with guarded WHERE
5. Run all tests and verify success criteria
