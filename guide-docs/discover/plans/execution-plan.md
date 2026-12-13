# Execution plan for Module 4

## Files to change

### 1. `claim_rules.py`
Replace the `raise NotImplementedError()` in `decide_claim()` with the implementation of the three rules.

**What will be added:**
- Helper function `_normalize_vendor(vendor: str) -> str` to normalize vendor names (lowercase, collapse spaces)
- Helper function `_rupees(amount: float) -> str` to format currency for the "checked" strings
- Logic to check FIN-001 (meal limit by grade)
- Logic to check FIN-003 (30-day deadline, comparing dates as `datetime.date` objects)
- Logic to check FIN-008 (duplicate detection using a set of (normalized_vendor, date) tuples)
- Decision logic that returns the correct decision/decided_by based on which checks passed
- Return dict with decision, decided_by, and checks list

**What will NOT change:**
- The function signature
- The docstring
- Any other function in the file (there are none currently)

## Tests to run

1. **`uv run pytest tests/test_module4.py`** — All 11 tests in the locked test file must pass
2. **`uv run pytest`** — All tests from earlier modules must still pass
3. **`uv run check.py`** — Code quality checks (linting, type hints, security patterns)

## What will NOT be done

- No changes to the given files: `claim_decision.py`, `receipt_flow.py`, `receipt_reader.py`, `claims_store.py`, `handler.py`, `tests/test_module4.py`
- No new test files (the locked tests are comprehensive)
- No configuration changes
- No changes to data files (rule_card.csv, employees.csv)
- No integration with external services (the function is pure)
