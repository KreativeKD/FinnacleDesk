# Requirement Verification Questions - Module 3a

## Questions

### Q1: Error handling for missing asker_id
When a request comes in with no asker_id in the meta (security breach or misconfiguration), what error message should the tool return?

**Options:**
A. "Missing asker_id in request metadata"  
B. "Unauthorized: cannot determine requester"  
C. "No asker provided"  
D. Other (please describe)

**Recommended:** A — Clear and specific for debugging, matches the test expectation ("asker" in message.lower()).

[Answer]:

---

### Q2: Empty claims result
When an employee has no claims (new employee, or no claims submitted yet), should the tool return an empty list `[]` or should it be treated differently?

**Options:**
A. Return empty list `[]`  
B. Return an error saying "No claims found"  
C. Return `null`  
D. Other (please describe)

**Recommended:** A — An empty list is the natural Python representation. The test `test_an_unknown_employee_gets_no_claims` expects `[]`.

[Answer]:

---

### Q3: Date format for expense_date and submitted_on
The CSV has dates. The rule says "dates as YYYY-MM-DD". Should we validate that dates in the CSV are in this format, or just pass them through as-is?

**Options:**
A. Pass them through as-is from the CSV (trust the data source)  
B. Parse and reformat to ensure YYYY-MM-DD  
C. Parse and validate, raising an error if format is wrong  
D. Other (please describe)

**Recommended:** A — The CSV is a trusted internal data source. The test expects "2026-12-07" exactly. Reformatting could introduce bugs.

[Answer]:

---

### Q4: Amount field format
The CSV has amounts as plain numbers. Should we return them as numbers or as strings with formatting (e.g., "4200.00")?

**Options:**
A. Return as numbers (integers or floats) exactly from the CSV  
B. Return as strings formatted with two decimal places  
C. Return as numbers but ensure they're floats with two decimals  
D. Other (please describe)

**Recommended:** A — JSON supports numbers natively. The description says "amounts in rupees" for the AI model's understanding, not for formatting. Simpler is safer.

[Answer]:

---

### Q5: Sort order
The requirement says "newest first". Which date field determines order: `expense_date` (when the expense occurred) or `submitted_on` (when the claim was filed)?

**Options:**
A. `expense_date` (when the expense occurred)  
B. `submitted_on` (when the claim was filed)  
C. Either, they should be the same  
D. Other (please describe)

**Recommended:** B — "Claims" in a finance context are sorted by submission date. The test checks claim_id order, which tracks submission: EXP-0031 submitted 2026-12-02, EXP-0027 submitted 2026-11-21, so newest first is EXP-0031 then EXP-0027.

[Answer]:

---

### Q6: CSV file location and error handling
The CSV is at `data/expense_claims.csv`. If the file is missing or unreadable, should the tool raise an error or return an empty list?

**Options:**
A. Raise an error (file is required infrastructure)  
B. Return empty list (graceful degradation)  
C. Log a warning and return empty list  
D. Other (please describe)

**Recommended:** A — If the data file is missing, the system is misconfigured. An error alerts the operator immediately. Returning `[]` could mask the problem.

[Answer]:

---

## Assumptions

1. **CSV structure is stable**: The columns in `data/expense_claims.csv` match the test expectations exactly: claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on.

2. **Employee ID format**: Employee IDs in the CSV are strings like "E012", "E017", matching the format in `employees.csv` and test cases.

3. **No concurrent modification**: The CSV file is read-only during tool execution. No locking is needed.

4. **Character encoding**: The CSV is UTF-8 encoded. `csv.DictReader` will handle it correctly with Python's default encoding.

5. **Status field**: The tool returns all claims regardless of status (pending, approved, rejected). Filtering by status is not in this module's scope.

6. **decided_by field**: May be empty for pending claims. The tool returns it as-is (empty string from CSV).

7. **Tool registration**: Adding the tool to `server.py` with the `@mcp.tool()` decorator is sufficient for FastMCP to register it. No separate configuration is needed.
