# Requirements verification questions for Module 4

## Question 1: Exact equality for the meal limit boundary
When a claim is exactly at the meal limit for the employee's grade (for example ₹2500 for a grade 3 employee), should it be approved or sent to manager review?

**Options:**
- A. Approved (at or under the limit passes) — **Recommended**
- B. Manager review (only strictly under the limit passes)
- C. Other (please describe)

**Why I recommend A:** The docstring says "at or under the limit for the employee's grade passes", and test_exactly_at_the_meal_limit_passes expects approval. This is also the safer default for employees: they know the limit and can claim up to it.

**[Answer]:** A

---

## Question 2: Age calculation for the 30-day deadline
When calculating if an expense is within the 30-day deadline, should we count the number of days between the expense date and today inclusively or exclusively?

**Options:**
- A. 30 days old passes, 31 days old fails (expense_date + 30 days >= today) — **Recommended**
- B. The expense must be strictly less than 30 days old (expense_date + 29 days >= today)
- C. Count calendar days differently
- D. Other (please describe)

**Why I recommend A:** The docstring says "at most max_age_days old passes (30 days passes, 31 fails)", and test_thirty_days_old_passes confirms an expense from 2026-11-09 (exactly 30 days before 2026-12-09) should pass. This means we calculate age = (today - expense_date).days and check if age <= 30.

**[Answer]:** A

---

## Question 3: Vendor normalization for duplicate detection
When comparing vendors to detect duplicates, how should we normalize vendor names?

**Options:**
- A. Convert to lowercase and collapse multiple spaces to single spaces, then compare — **Recommended**
- B. Convert to lowercase, remove all spaces, then compare
- C. Keep original case but collapse spaces
- D. Other (please describe)

**Why I recommend A:** The docstring says "ignoring capitals and extra spaces", and test_a_duplicate_is_refused_by_fin_008 shows "CAFE AROMA" matching "Cafe  Aroma " (with extra internal and trailing spaces). This means we normalize by lowercasing and replacing multiple spaces with single spaces, plus stripping leading/trailing spaces.

**[Answer]:** A

---

## Question 4: When multiple rules fail
If more than one rule fails (for example a claim is both over the limit and past the deadline), which decided_by value should be returned?

**Options:**
- A. The first rule that failed in the order FIN-001, FIN-003, FIN-008 — **Recommended**
- B. The most severe failure (refusals before manager reviews)
- C. List all failed rules
- D. Other (please describe)

**Why I recommend A:** The docstring says "in this order" for the three rules, and test_a_duplicate_wins_over_the_deadline shows that FIN-008 (duplicate) takes precedence over FIN-003 (deadline) when both apply. The natural interpretation is: check each rule in order and stop at the first refusal, otherwise go to manager review if any check failed.

**[Answer]:** A

---

## Question 5: Handling unknown or missing employee grade
When an employee's grade is an empty string or not found in the meal_limit rules, what should happen?

**Options:**
- A. Manager review with decided_by "" (anything not clearly fine goes to a person) — **Recommended**
- B. Refuse the claim with a specific rule
- C. Use a default limit
- D. Other (please describe)

**Why I recommend A:** The docstring says "anything not clearly fine goes to a person, never to approval", and test_no_known_limit_for_the_grade_goes_to_the_manager confirms that a claim with grade="" goes to manager_review. The FIN-001 check would record passed=False.

**[Answer]:** A

---

## Assumptions I'm making

1. **Date format:** The expense_date in the claim dict is always a string in ISO format "YYYY-MM-DD", and today is a datetime.date object. I'll convert expense_date to a date object for comparison.

2. **earlier_claims structure:** Each item in earlier_claims is a dict with at least "vendor" (string) and "expense_date" (string in ISO format).

3. **Check structure:** Each check dict has four keys: "rule_id" (string like "FIN-001"), "name" (human-readable string), "checked" (a string describing what was compared), and "passed" (boolean).

4. **Decision priority:** Refusals (FIN-003 or FIN-008) are returned immediately. If all three rules pass, the decision is "approved" with decided_by "AUTO-001". If FIN-001 fails but FIN-003 and FIN-008 pass, the decision is "manager_review" with decided_by "".

5. **Rules are always checked in order:** Even if a claim will be refused, all three checks are recorded in the checks list, but the decision is made by the first failure.

If any of these assumptions are incorrect, please let me know!
