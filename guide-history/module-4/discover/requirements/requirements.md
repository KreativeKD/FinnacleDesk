# Requirements for Module 4: decide_claim()

## Goal
Implement `decide_claim()` in `claim_rules.py` to decide whether an expense claim should be approved, refused, or sent to manager review using three business rules checked in plain Python code. The function must be pure (no AI calls, no files, no database, no clock) so it's easy to test and impossible to fool with manipulated receipt text.

## Functional requirements

### FR-1: Check FIN-001 meal limit by grade
The claim amount must be at or under the meal limit for the employee's grade. If the grade has no limit in the rules dict, or if the amount exceeds the limit, the check fails.
- **Test:** A claim for ₹2500 from a grade 3 employee (limit ₹2500) passes. A claim for ₹2501 fails and goes to manager review. A claim with grade="" fails.

### FR-2: Check FIN-003 thirty-day deadline
The expense date must be at most 30 days old (age in calendar days ≤ max_age_days from rules). Calculate age as `(today - expense_date).days` where both are `datetime.date` objects.
- **Test:** An expense from 30 days ago passes. An expense from 31 days ago is refused with decided_by "FIN-003".

### FR-3: Check FIN-008 duplicate detection
The claim is refused if an earlier claim has the same vendor and expense date. Vendors are compared ignoring capitals and extra spaces: normalize by converting to lowercase, replacing multiple spaces with single spaces, and stripping. Build a set of (normalized_vendor, date) pairs once from earlier_claims for O(1) lookup.
- **Test:** "Cafe  Aroma " on 2026-12-07 matches earlier claim "CAFE AROMA" on 2026-12-07 and is refused with decided_by "FIN-008".

### FR-4: Decision logic
- If all three checks pass: decision "approved", decided_by "AUTO-001"
- If FIN-008 fails (duplicate): decision "refused", decided_by "FIN-008"
- If FIN-003 fails but FIN-008 passes: decision "refused", decided_by "FIN-003"
- If only FIN-001 fails: decision "manager_review", decided_by ""
- Anything not clearly fine goes to manager review, never to approval

### FR-5: Return structure
Return a dict with three keys:
- `"decision"`: one of "approved", "refused", "manager_review"
- `"decided_by"`: "AUTO-001" for approval, "FIN-003" or "FIN-008" for refusal, "" for manager review
- `"checks"`: list of three check dicts, one per rule, in order FIN-001, FIN-003, FIN-008

Each check dict has four keys:
- `"rule_id"`: "FIN-001", "FIN-003", or "FIN-008"
- `"name"`: human-readable rule name
- `"checked"`: string describing what was compared (the evidence)
- `"passed"`: boolean

## Guardrails

**G-1: Never approve anything unclear**
If the employee's grade has no known meal limit, the check fails and the claim goes to manager review. The code cannot assume a default limit or guess what's safe.

**G-2: Dates are compared as dates, never as text**
Convert the expense_date string to a `datetime.date` object before calculating age. Text comparison like "2026-11-08" < "2026-12-09" would work for ISO dates but would fail for other formats and makes the intent less clear.

**G-3: Duplicate detection must be efficient**
Build the set of (vendor, date) pairs once before checking any claim, not inside a loop for each vendor. This makes each duplicate check O(1) instead of O(n), which matters when an employee has filed hundreds of claims.

**G-4: Pure function with no side effects**
The function takes all its data as arguments and returns a result. No calls to files, databases, the system clock, or APIs. This makes it easy to test (no mocking needed) and impossible to manipulate with malicious receipt text.

## How each requirement will be tested

- **FR-1:** `test_exactly_at_the_meal_limit_passes`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`, `test_the_limit_depends_on_the_grade`, `test_no_known_limit_for_the_grade_goes_to_the_manager`
- **FR-2:** `test_thirty_days_old_passes`, `test_thirty_one_days_old_is_refused_by_fin_003`
- **FR-3:** `test_a_duplicate_is_refused_by_fin_008`, `test_same_vendor_on_another_day_is_not_a_duplicate`
- **FR-4:** `test_a_claim_that_passes_all_three_rules_is_approved`, `test_a_duplicate_wins_over_the_deadline`
- **FR-5:** `test_each_check_says_what_was_compared` (checks all three checks have rule_id, name, checked, passed)
- **G-4:** All tests run with no external dependencies, just the function and test data
