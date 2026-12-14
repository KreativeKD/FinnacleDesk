# Code generation plan for Module 4

## Steps

- [x] **Step 1:** Add helper function `_normalize_vendor(vendor: str) -> str` that converts to lowercase, collapses multiple spaces to single spaces, and strips leading/trailing spaces
- [x] **Step 2:** Add helper function `_rupees(amount: float) -> str` that formats currency for the "checked" strings (₹2,500 or ₹1,234.50)
- [x] **Step 3:** In `decide_claim()`, parse the expense_date string to a `datetime.date` object for comparison
- [x] **Step 4:** Build a set of (normalized_vendor, expense_date) tuples from `earlier_claims` for O(1) duplicate lookup
- [x] **Step 5:** Implement FIN-001 check: look up the meal limit for the employee's grade, compare with claim amount, record the check with rule_id, name, what was compared (grade, limit, amount), and passed boolean
- [x] **Step 6:** Implement FIN-003 check: calculate age in days as `(today - expense_date).days`, compare with `rules["max_age_days"]`, record the check with what was compared (age, limit), and passed boolean
- [x] **Step 7:** Implement FIN-008 check: normalize the claim's vendor and check if `(normalized_vendor, expense_date)` is in the earlier claims set, record the check with what was compared, and passed boolean
- [x] **Step 8:** Implement decision logic: if FIN-008 failed return refused with decided_by "FIN-008", else if FIN-003 failed return refused with decided_by "FIN-003", else if any check failed return manager_review with decided_by "", else return approved with decided_by "AUTO-001"
- [x] **Step 9:** Return the dict with decision, decided_by, and checks (list of three check dicts)
- [x] **Step 10:** Run `uv run pytest tests/test_module4.py` to verify all 11 tests pass
- [x] **Step 11:** Run `uv run pytest` to verify all earlier module tests still pass
- [x] **Step 12:** Run `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` to verify end-to-end approval
- [x] **Step 13:** Run `uv run check.py` to verify code quality
