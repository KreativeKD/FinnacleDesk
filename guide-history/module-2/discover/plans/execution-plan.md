# Execution Plan - Module 2

## Files to Change

### 1. `build_index.py` - `split_into_rules()` function
**What:** Fill the function that splits the cleaned handbook text into individual rules.

**How:** 
- Use `RULE_ID_PATTERN.finditer()` to find all rule headings (e.g., "### **FIN-001 Meals**")
- For each match, extract the rule_id (group 1) and title (group 2)
- Extract the text from after the heading to before the next heading (or end of file)
- Strip whitespace from the text
- Build full_content as `f"{rule_id} {title}\n\n{text}"`
- Return a list of dicts with keys: rule_id, title, text, full_content

**Lines affected:** Approximately 10-15 lines inside the function body

### 2. `handbook_search.py` - `search()` function
**What:** Fill the function that finds the TOP_K most similar handbook passages for a question.

**How:**
- Call `embed_question(question)` to get the question vector
- Call `open_collection()` to get the Chroma collection
- Use `collection.query(query_embeddings=[...], n_results=TOP_K)` to find closest passages
- Extract the results: ids, distances, and metadatas
- For each result, calculate score = max(0, min(1, 1 - distance))
- Build a list of dicts with rule_id, title, text, source (from metadata), and score
- Return the list (already in best-first order from Chroma)

**Lines affected:** Approximately 15-20 lines inside the function body

### 3. `handbook_search.py` - `found_rule_ids()` function
**What:** Fill the function that filters rule IDs in the reply to only those found by search.

**How:**
- Extract the set of rule IDs from passages: `{p["rule_id"] for p in passages}`
- Use `RULE_ID.findall(reply)` to find all rule IDs mentioned in the reply
- Keep only IDs that are in the passages set
- Deduplicate while preserving order (use a dict or seen set)
- Return the filtered, ordered list

**Lines affected:** Approximately 8-10 lines inside the function body

## Tests to Run

1. **Unit tests:** `uv run pytest tests/test_module2.py -v`
   - Expected: All tests pass except the live test (which is skipped)
   
2. **Index building:** `uv run build_index.py`
   - Expected: Ends with "Rules indexed: 12"
   
3. **Real query - valid rule:** `uv run ask.py "What is my meal limit?" --as E012`
   - Expected: Reply cites FIN-001, citations list shows only FIN-001
   
4. **Real query - fake rule:** `uv run ask.py "What does rule FIN-099 say?" --as E012`
   - Expected: No citation for FIN-099 shown
   
5. **Code quality:** `uv run check.py`
   - Expected: All checks pass

## What We Will Not Do

- **No changes to given helpers:** `open_collection()`, `embed_question()`, download logic, embedding logic in build_index.py remain unchanged
- **No changes to handler.py or main.py:** The integration code that uses our functions stays as-is
- **No changes to tests/test_module2.py:** This file is locked
- **No dependency changes:** Keep chromadb at 1.5.9 as pinned
- **No new features:** Just the three functions specified; no caching, no relevance filtering beyond TOP_K, no query expansion
- **No .env changes:** Keys stay in .env, never printed or logged

## Estimated Scope

**Total lines of new code:** ~35-45 lines across three functions
**Files modified:** 2 (build_index.py, handbook_search.py)
**Complexity:** Low to medium - standard RAG pattern with text parsing and vector search
