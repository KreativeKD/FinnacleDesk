# Requirements - Module 3a: Expense Claims Tool

## Goal
Add a secure MCP tool `get_my_expense_claims` that returns an employee's own expense claims, enforcing data isolation so an employee can never see another employee's claims regardless of how the AI model phrases the request.

## Functional Requirements

### FR1: Tool Declaration
The tool `get_my_expense_claims` is declared in `finnacle_mcp_server/server.py` with the `@mcp.tool()` decorator, following the pattern of `search_handbook`.

**Test:** `test_the_tool_exists()` checks that the MCP server lists `get_my_expense_claims` as an available tool.

### FR2: Zero-Input Interface
The tool accepts no input parameters. Its Pydantic input model has no fields, so the AI model has no way to specify an employee ID.

**Test:** `test_the_tool_takes_no_inputs()` verifies the tool's input schema has no properties.

### FR3: Secure Asker Identification
The tool reads who is asking from `ctx.request_context.meta.asker_id` using `getattr(ctx.request_context.meta, "asker_id", None)`. The asker_id comes from the system (via `mcp_runtime.py`), never from the AI model's arguments.

**Test:** All tests pass `asker_id` through `call_tool(..., asker_id)`, which puts it in the request meta. The tool reads it from there.

### FR4: Missing Asker Rejection
If `asker_id` is `None` (missing from meta), the tool raises an error with a message containing the word "asker".

**Test:** `test_a_call_with_no_asker_is_refused()` calls the tool without meta, expects `isError=True` and "asker" in the error message.

### FR5: Claims Data Loading
The tool reads `data/expense_claims.csv` using Python's `csv.DictReader`. If the file is missing or unreadable, the tool raises an error (the file is required infrastructure).

**Test:** Implicitly tested by all passing tests. If the CSV is missing, tests fail with a clear error.

### FR6: Employee-Specific Filtering
The tool returns only the claims where `employee_id` matches the asker's ID. If the employee has no claims, the tool returns an empty list `[]`.

**Test:** `test_an_employee_sees_only_their_own_claims()` checks E017 sees only EXP-0033. `test_claims_come_newest_first()` checks E012 sees only E012's claims. `test_an_unknown_employee_gets_no_claims()` checks E999 gets `[]`.

### FR7: Newest First Ordering
The tool sorts claims by `submitted_on` date, newest first (descending order).

**Test:** `test_claims_come_newest_first()` checks E012's claims come back as [EXP-0031, EXP-0027], matching submission dates 2026-12-02 and 2026-11-21.

### FR8: Complete Field Return
Each claim returned includes all CSV columns: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, `submitted_on`. Dates remain as YYYY-MM-DD strings from the CSV. Amounts remain as numbers (int or float).

**Test:** `test_each_claim_has_the_described_fields()` checks E017's claim has all eight fields and that `expense_date` is "2026-12-07".

### FR9: JSON Serialization
The tool returns a JSON string (via `json.dumps(..., ensure_ascii=False)`) containing a list of claim dictionaries.

**Test:** All tests parse the tool's result with `json.loads()`. The runtime in `mcp_runtime.py` does this in `call_tool()`.

### FR10: AI Model Documentation
The tool's docstring describes for the AI model: what it returns (list of expense claims), that it takes no input, and each field's meaning (dates as YYYY-MM-DD, amounts in rupees, status values).

**Test:** Manual review of the docstring. The AI model will read this in module 3b when it decides whether to call the tool.

## Guardrails

**G1: No Employee ID in Arguments**  
The tool's input schema has zero fields. The AI model writes the tool's arguments, so giving it an `employee_id` parameter would let it request any employee's data. The Pydantic input model enforces this at the type level.

*Enforcement:* Pydantic `BaseModel` with no fields. FastMCP generates the input schema from this model. Test: `test_the_tool_takes_no_inputs()`.

**G2: Asker ID from System Only**  
The `asker_id` is read from `ctx.request_context.meta`, which the desk's backend (`mcp_runtime.py`) populates from the authenticated user session. The MCP protocol keeps `meta` separate from `arguments`, so the AI model cannot set it.

*Enforcement:* `mcp_runtime.call_tool()` passes `meta={"asker_id": asker_id}`. The MCP library transmits this separately from tool arguments. Test: all tests pass `asker_id` to `call_tool()`, not in the tool's arguments.

**G3: Data Isolation by Filtering**  
The tool filters claims by exact string match: `row["employee_id"] == asker_id`. An employee with ID "E017" gets only rows where the CSV's employee_id column is "E017".

*Enforcement:* List comprehension `[row for row in reader if row["employee_id"] == asker_id]`. Test: `test_an_employee_sees_only_their_own_claims()` and `test_claims_come_newest_first()` verify no cross-contamination.

**G4: Logging to stderr Only**  
The MCP server communicates over stdout using JSON-RPC. Any print to stdout breaks the protocol. All logging uses Python's `logging` module, which writes to stderr by default.

*Enforcement:* Use `logger.info(...)` from the module's logger, never `print()`. Test: if stdout is corrupted, the MCP connection fails and all tests fail immediately.

## How Each Requirement Will Be Tested

| Requirement | Test Method |
|---|---|
| FR1 | `uv run pytest tests/test_module3a.py::test_the_tool_exists` lists the tool |
| FR2 | `uv run pytest tests/test_module3a.py::test_the_tool_takes_no_inputs` checks input schema |
| FR3 | All tests pass asker_id via meta; tool reads it |
| FR4 | `uv run pytest tests/test_module3a.py::test_a_call_with_no_asker_is_refused` |
| FR5 | All tests implicitly check CSV is loaded (they expect real data) |
| FR6 | `uv run pytest tests/test_module3a.py::test_an_employee_sees_only_their_own_claims` and `::test_an_unknown_employee_gets_no_claims` |
| FR7 | `uv run pytest tests/test_module3a.py::test_claims_come_newest_first` |
| FR8 | `uv run pytest tests/test_module3a.py::test_each_claim_has_the_described_fields` |
| FR9 | All tests parse JSON; `mcp_runtime.call_tool()` does `json.loads(text)` |
| FR10 | Manual inspection of docstring |
| G1–G4 | Covered by FR2, FR3, FR6, and successful test execution |

**Integration:** `uv run tools_check.py --as E017` and `--as E012` verify the tool works through the full MCP runtime stack, as the desk will use it.

**Regression:** `uv run check.py` confirms the existing desk (Modules 1 and 2) still works.
