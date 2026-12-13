# Code Generation Plan - Module 2

## Step 1: Implement `split_into_rules()` in build_index.py
- [x] Use `RULE_ID_PATTERN.finditer(text)` to find all rule heading matches
- [x] Convert matches to a list to get positions
- [x] For each match index, extract rule_id (group 1) and title (group 2)
- [x] Calculate text start position (after the heading line)
- [x] Calculate text end position (start of next heading, or end of text)
- [x] Extract and strip the rule text
- [x] Build full_content as `f"{rule_id} {title}\n\n{text}"`
- [x] Append dict with all four fields to results list
- [x] Return the complete list of rules

## Step 2: Implement `search()` in handbook_search.py
- [x] Call `embed_question(question)` to get the query vector
- [x] Call `open_collection()` to get the Chroma collection
- [x] Query the collection with `collection.query(query_embeddings=[question_vector], n_results=TOP_K)`
- [x] Extract results: ids[0], distances[0], metadatas[0]
- [x] Loop through results and build passage dicts
- [x] For each passage, calculate score as `max(0.0, min(1.0, 1.0 - distance))`
- [x] Extract metadata fields: rule_id, title, text, source
- [x] Build passage dict with all fields including score
- [x] Return the list of passages (already in best-first order)

## Step 3: Implement `found_rule_ids()` in handbook_search.py
- [x] Create a set of rule IDs from passages: `{p["rule_id"] for p in passages}`
- [x] Use `RULE_ID.findall(reply)` to find all rule IDs mentioned in the reply
- [x] Create an empty result list and a seen set for deduplication
- [x] Loop through found IDs in order
- [x] For each ID, check if it's in the passages set and not already seen
- [x] If valid and new, add to result list and mark as seen
- [x] Return the filtered, deduplicated, ordered list

## Step 4: Run tests and verify
- [x] Run `uv run pytest tests/test_module2.py -v` and confirm all tests pass (live skipped)
- [x] Check the test output shows correct behavior for all test cases
- [x] Verify no errors or warnings in test output

## Step 5: Build the index with real data
- [x] Run `uv run build_index.py` with the GEMINI_API_KEY set
- [x] Verify it completes successfully
- [x] Confirm the final output shows "Rules indexed: 12"
- [x] Check that chroma_data/ directory is created

## Step 6: Test with real queries
- [x] Run `uv run ask.py "What is my meal limit?" --as E012`
- [x] Verify the reply mentions FIN-001
- [x] Verify the citations list shows FIN-001
- [x] Verify no made-up rule IDs appear in citations
- [x] Run `uv run ask.py "What does rule FIN-099 say?" --as E012`
- [x] Verify that FIN-099 does NOT appear in the citations list

## Step 7: Run code quality checks
- [x] Run `uv run check.py`
- [x] Verify all checks pass
- [x] Review any warnings or suggestions
