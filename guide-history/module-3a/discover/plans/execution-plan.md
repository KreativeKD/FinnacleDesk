# Execution Plan - Module 3a

## Files to Change

### 1. `finnacle_mcp_server/server.py` (modify)
Add the `get_my_expense_claims` tool after the existing `search_handbook` tool. The addition includes:
- An empty Pydantic input model `GetMyExpenseClaimsInput(BaseModel)` with no fields
- The tool function decorated with `@mcp.tool()`
- Logic to read asker_id from context meta
- CSV loading from `data/expense_claims.csv`
- Filtering by employee_id
- Sorting by submitted_on date, newest first
- JSON serialization with `ensure_ascii=False`

## Tests to Write

No new test files. The locked test file `tests/test_module3a.py` already contains all the tests this module must pass.

## Tests to Run

1. **`uv run pytest tests/test_module3a.py`** - Run all 7 locked tests for the claims tool
2. **`uv run tools_check.py --as E017`** - Verify E017 sees only EXP-0033
3. **`uv run tools_check.py --as E012`** - Verify E012 sees only their two claims in correct order
4. **`uv run check.py`** - Verify existing desk functionality (Modules 1 and 2) still works

## What This Plan Will Not Do

- No changes to `mcp_runtime.py` - it already passes asker_id correctly
- No changes to the locked test file `tests/test_module3a.py`
- No changes to `handler.py` - the agent that calls this tool comes in module 3b
- No changes to the CSV data files
- No new error handling beyond what the requirements specify (missing asker, missing CSV)
- No claim status filtering - returns all claims regardless of status
- No pagination - returns all claims for the employee

## Work Breakdown

This is one unit of work:
1. Add the input model and tool function to `server.py`
2. Run the four test commands
3. Fix any issues revealed by tests
4. Verify all success criteria are met

## Why This Approach

The pattern already exists in `search_handbook`: read asker from meta, use a Pydantic input model, return JSON. I'm following that exact pattern for consistency and to minimize risk. The CSV library is in Python's standard library, so no new dependencies are needed. Sorting is a simple `sorted()` call with a date string key - since the dates are in ISO format (YYYY-MM-DD), alphabetical sorting gives chronological order.
