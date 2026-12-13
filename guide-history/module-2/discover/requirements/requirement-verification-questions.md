# Requirements Verification Questions - Module 2

## Questions

### Q1: Rule text boundaries
When extracting a rule's text, should leading and trailing whitespace be trimmed?
- **A) Yes, strip whitespace from both ends** ← Recommended
- B) No, keep all whitespace exactly as it appears
- C) Strip leading only
- D) Other (please describe)

**Reason:** Cleaner text improves embedding quality and makes the passages more readable.

[Answer]:

---

### Q2: Empty or malformed rules
If the handbook contains a rule heading (matching RULE_ID_PATTERN) but no text before the next heading, should we:
- **A) Include it with empty text** ← Recommended
- B) Skip it entirely
- C) Raise an error
- D) Other (please describe)

**Reason:** The test expects 12 rules, so we need to handle all headings consistently.

[Answer]:

---

### Q3: Score boundary enforcement
When calculating score = 1 - distance, if the distance is negative or greater than 1 (unusual but possible with floating point), should we:
- **A) Clamp to [0, 1] range using max(0, min(1, score))** ← Recommended
- B) Raise an error
- C) Return the raw value
- D) Other (please describe)

**Reason:** Scores must be between 0 and 1 for consistency and to avoid confusing the finance team.

[Answer]:

---

### Q4: Rule ID extraction in found_rule_ids()
When scanning the reply for rule IDs, should we:
- **A) Use the RULE_ID pattern (capital letters, hyphen, three digits) to find all mentions** ← Recommended
- B) Look for exact string matches only
- C) Case-insensitive matching
- D) Other (please describe)

**Reason:** The reply might mention rules in various contexts; using the established pattern ensures consistency.

[Answer]:

---

### Q5: Duplicate rule IDs in reply
If a reply mentions the same rule ID multiple times (e.g., "Per FIN-001... and also FIN-001..."), should found_rule_ids() return:
- **A) Only the first occurrence (deduplicated list)** ← Recommended
- B) All occurrences (with duplicates)
- C) Count of occurrences
- D) Other (please describe)

**Reason:** The desk shows each rule once as a source, so deduplication makes sense.

[Answer]:

---

### Q6: Order of returned rule IDs
The spec says "in the order the reply first names them." Should this be:
- **A) The order they first appear in the reply text** ← Recommended
- B) The order they appear in the passages list
- C) Alphabetical order
- D) Other (please describe)

**Reason:** Following the reply's narrative order helps readers track the answer's logic.

[Answer]:

---

## Assumptions

1. **Handbook structure:** The saved handbook in `handbook/finance-policy.md` is well-formed with exactly 12 rules, each with a heading matching RULE_ID_PATTERN.

2. **Chroma distance metric:** The collection uses cosine distance (as set in build_index.py with `"hnsw:space": "cosine"`), which always returns values between 0 and 2 for normalized vectors.

3. **Embedding consistency:** Gemini's embeddings are normalized or Chroma normalizes them, so cosine distance calculations are consistent.

4. **TOP_K constant:** The value of TOP_K (5) in handbook_search.py is sufficient for the desk's needs and matches what handler.py expects.

5. **No special characters in rule IDs:** Rule IDs follow the pattern strictly (e.g., FIN-001, AUTO-001) with no variations like "FIN-1" or "fin-001".

6. **Thread safety:** The search functions will be called from a single-threaded context (FastAPI with default settings), so no locking is needed around Chroma operations.
