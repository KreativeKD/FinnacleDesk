# Code Generation Plan - Module 3a

## Steps

### Step 1: Add the empty input model
- [x] Add `GetMyExpenseClaimsInput(BaseModel)` class after `SearchHandbookInput`
- [x] The class body is `pass` only - no fields
- [x] This enforces that the tool accepts no arguments from the AI model

### Step 2: Add the tool function signature and decorator
- [x] Add `@mcp.tool()` decorator
- [x] Function name: `get_my_expense_claims`
- [x] Parameters: `ctx: Context` only (no user-provided inputs)
- [x] Return type: `str` (JSON string)

### Step 3: Write the tool's docstring for the AI model
- [x] First line: what the tool does
- [x] State that it takes no input
- [x] List each return field: claim_id, employee_id, expense_date (YYYY-MM-DD), vendor, category, amount (rupees), status, decided_by, submitted_on (YYYY-MM-DD)
- [x] State the sort order: newest first by submission date
- [x] Keep it clear and factual for the AI model to read

### Step 4: Read and validate the asker_id
- [x] Use `asker_id = getattr(ctx.request_context.meta, "asker_id", None)`
- [x] If `asker_id is None`, raise `ValueError("Missing asker_id in request metadata")`
- [x] Log with `logger.info("get_my_expense_claims called by %s", asker_id)`

### Step 5: Load and parse the CSV
- [x] Import `csv` and `Path` at the top of the file
- [x] Open `data/expense_claims.csv` using `Path(__file__).parent / "data" / "expense_claims.csv"`
- [x] Use `csv.DictReader` with UTF-8 encoding
- [x] Let FileNotFoundError propagate if the file is missing (required infrastructure)

### Step 6: Filter claims by employee_id
- [x] Read all rows into a list: `claims = list(reader)`
- [x] Filter: `my_claims = [row for row in claims if row["employee_id"] == asker_id]`
- [x] This ensures exact string match, no partial matches or SQL injection risk

### Step 7: Convert amount to number
- [x] For each claim in my_claims, convert `claim["amount"]` from string to int: `int(claim["amount"])`
- [x] Store back in the dictionary
- [x] This matches the test expectation that amounts are numbers, not strings

### Step 8: Sort by submitted_on, newest first
- [x] Use `sorted(my_claims, key=lambda c: c["submitted_on"], reverse=True)`
- [x] The dates are YYYY-MM-DD strings, so alphabetical sort gives chronological order
- [x] `reverse=True` puts newest (later date) first

### Step 9: Return as JSON
- [x] Use `json.dumps(my_claims, ensure_ascii=False)` to serialize
- [x] Return the JSON string
- [x] The `ensure_ascii=False` matches the pattern in `search_handbook`

### Step 10: Run all tests
- [x] `uv run pytest tests/test_module3a.py` - all 7 tests must pass
- [x] `uv run tools_check.py --as E017` - verify output lists EXP-0033 only
- [x] `uv run tools_check.py --as E012` - verify output lists EXP-0031, EXP-0027 in that order
- [x] `uv run check.py` - all checks must pass

## Technical Decisions

**Why no Pydantic validation on the CSV data?**  
The CSV is a trusted internal data source, not user input. Over-validating adds complexity and could break if the data has minor variations. The tests will catch data format issues.

**Why read the whole CSV into memory?**  
The CSV is small (synthetic test data with ~6 rows). For production with thousands of claims, we'd use a database, but that's outside this module's scope.

**Why convert amount to int not float?**  
The CSV has whole numbers (650, 4200). Python's CSV reader gives strings. `int()` is simpler than `float()` and matches the data. If the CSV later has decimals, the tests will catch it.

**Why lambda for sort key instead of operator.itemgetter?**  
Both work. Lambda is more readable for students learning Python, and the performance difference is negligible for small lists.
