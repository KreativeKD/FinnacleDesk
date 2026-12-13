# Requirements - Module 2: RAG over the Handbook

## Goal
Implement retrieval-augmented generation (RAG) so the desk answers Finance questions using the company handbook instead of Gemini's general knowledge. The desk must show only real rule IDs as sources, never made-up ones like FIN-099.

## Functional Requirements

### FR1: Split handbook into rules
The system **must** split the handbook into individual rules, one passage per rule heading. Each rule has:
- `rule_id`: extracted from the heading (e.g., "FIN-001")
- `title`: the rule's name (e.g., "Meals")
- `text`: the rule's content from after its heading to before the next heading, with whitespace trimmed
- `full_content`: formatted as `"{rule_id} {title}\n\n{text}"` for embedding

**Test:** `split_into_rules()` returns exactly 12 rules from the handbook, each with all four fields. FIN-001's text contains "2,500" but not "FIN-003".

### FR2: Search by semantic similarity
The system **must** find the TOP_K (5) handbook passages most similar to a question by embedding both and comparing vectors. Each result includes the passage's metadata and a similarity score.

**Test:** Given a fake embedder pointing at FIN-003, `search()` returns FIN-003 first with score > 0.99.

### FR3: Score calculation
The system **must** calculate each passage's score as `1 - cosine_distance`, clamped to [0, 1]. Higher scores mean better matches.

**Test:** All returned scores are between 0.0 and 1.0, sorted best-first (descending).

### FR4: Return best matches first
The system **must** return passages in descending score order (best match first), limited to TOP_K results.

**Test:** The scores list equals itself sorted in reverse order.

### FR5: Filter rule IDs in reply
The system **must** extract rule IDs from the AI's reply (using the RULE_ID pattern) and return only those that appear in the search results, in the order the reply first mentions them, deduplicated.

**Test:** A reply mentioning "FIN-099 and FIN-001" with passages containing only FIN-001 returns `["FIN-001"]`.

### FR6: Include passage metadata
Each search result **must** include `rule_id`, `title`, `text`, `source` (from Chroma metadata), and `score`.

**Test:** The first passage dict contains all five keys.

## Guardrails

### G1: No invented sources
The system **must never** show a rule ID as a source unless the search actually found it. Made-up IDs like FIN-099 are excluded.

**How enforced:** `found_rule_ids()` checks each ID in the reply against the passages list; unmatched IDs are dropped.

**Test:** A reply citing "FIN-099" (not in passages) results in zero citations shown to the user.

### G2: No secrets in code
API keys **must** stay in `.env` and never be printed, logged, or written to files.

**How enforced:** Code uses `os.getenv("GEMINI_API_KEY")` only, never echoes key values.

**Test:** Key check command finds no keys in staged files.

### G3: Use given components unchanged
The system **must** use the given helpers (download, embedding, collection opening) without modification. Only the three specified functions change.

**How enforced:** Code review and diff inspection confirm no changes to given functions.

**Test:** Only `build_index.py` and `handbook_search.py` show changes; `handler.py`, tests, and helpers are unchanged.

## How Requirements Will Be Tested

1. **Unit tests:** `uv run pytest tests/test_module2.py` passes all tests (live test skipped)
2. **Index building:** `uv run build_index.py` outputs "Rules indexed: 12"
3. **Real query test:** `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001
4. **Made-up ID test:** `uv run ask.py "What does rule FIN-099 say?" --as E012` shows no FIN-099 citation
5. **Code quality:** `uv run check.py` passes all checks
6. **Security:** Key check on staged files finds nothing
