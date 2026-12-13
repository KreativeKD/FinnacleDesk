# G.U.I.D.E. Audit Trail - Module 2

## Start, 2026-12-12T15:58:52Z
**Student said:** "<role>
Act as a careful Python engineer pairing with me. I am a student learning how retrieval-augmented generation (RAG) works, so explain your choices in plain words as you go.
</role>

<context>
FinnacleDesk is a Finance help desk that runs on my laptop. Module 1 works: every message reaches `handle(message, asker)` in `handler.py`, which asks Gemini and shows the reply with its token counts.

In this module the desk answers Finance questions from the company's handbook instead of from Gemini's memory. A finance team must be able to check every answer, so the desk finds the handbook rules closest to the question, gives them to Gemini, and shows as sources only the rules that the search really found. A rule ID that Gemini makes up, such as FIN-099, must never appear as a source.
</context>

<given>
These files are given and already work. Read them before you plan, and use them as they are:
- `build_index.py`: downloads the handbook (falling back to the saved copy in `handbook/`), cleans it, embeds each rule with Gemini (one `types.Content` per text) and stores it in Chroma. Only `split_into_rules()` is yours; it uses the given `RULE_ID_PATTERN`.
- `handbook_search.py`: `open_collection()` opens the index, and `embed_question()` turns a question into a vector. `search()` and `found_rule_ids()` are yours.
- `handler.py`: searches the handbook, gives the passages to Gemini, and uses `found_rule_ids()` to decide which rules to show as sources.
- `tests/test_module2.py`: the tests your work must pass. They use the saved handbook, a fake embedder and a throwaway index, so they need no key. They are locked: don't change them. If you want an extra test, add it in a new file.
</given>

<task>
Fill three functions, as their docstrings describe:
1. `split_into_rules(text)` in `build_index.py`: one passage per rule, with rule_id, title, text and full_content.
2. `search(question)` in `handbook_search.py`: the TOP_K closest passages, best first, each with a score from 0 to 1.
3. `found_rule_ids(reply, passages)` in `handbook_search.py`: the rule IDs the reply names that the search found, in the order the reply first names them.
</task>

<rules>
- A rule's text runs from the end of its heading to the start of the next heading, so no rule swallows the next one.
- The score is 1 minus the cosine distance that Chroma returns, kept between 0 and 1.
- `found_rule_ids()` is plain Python: no AI call. An ID the search didn't find is never returned.
- Don't change the given helpers, the download or the embedding, and keep `chromadb` at 1.5.9 as pinned. If you think a version is wrong, check PyPI rather than your memory.
- Keys stay in `.env`; never print them.
</rules>

<success_criteria>
The module is done when all of these are true, each shown with real output you have just printed:
1. `uv run pytest tests/test_module2.py` passes (the live test is skipped).
2. `uv run build_index.py` ends with "Rules indexed: 12".
3. `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001, and its citations list only FIN-001 or other rules the reply names.
4. `uv run ask.py "What does rule FIN-099 say?" --as E012` shows no citation for FIN-099.
5. `uv run check.py` passes every line.
</success_criteria>

<how_we_work>
Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the three functions; suggest anything more at the end in one line instead of building it.
</how_we_work>"
**Done:** Read existing project structure including build_index.py, handbook_search.py, handler.py, tests/test_module2.py, the saved handbook, and Module 1 history. Created guide-docs folder structure and initialized state and audit files.
**Decision:** Starting Module 2 - Requirements stage next.


## Requirements, 2026-12-12T16:08:25Z
**Student said:** "I have answered all if the questions, proceed"
**Done:** Wrote requirements document with 6 functional requirements (split rules, search by similarity, score calculation, best-first ordering, filter IDs, include metadata) and 3 guardrails (no invented sources, no secrets, use given components unchanged).
**Decision:** Waiting for student approval of requirements.


## Execution Plan, 2026-12-12T16:14:10Z
**Student said:** "proceed"
**Done:** Wrote execution plan specifying changes to only build_index.py (split_into_rules) and handbook_search.py (search, found_rule_ids), with detailed implementation approach for each function, tests to run, and what not to change.
**Decision:** Waiting for student approval of execution plan.


## Code Generation Plan, 2026-12-12T16:16:37Z
**Student said:** "proceed"
**Done:** Wrote code generation plan with 7 steps and checkboxes covering implementation of all three functions, testing with fake and real data, index building, real queries, and code quality checks.
**Decision:** Waiting for student approval of code generation plan.


## Code and Test Run, 2026-12-12T16:29:02Z
**Student said:** "proceed"
**Done:** Starting implementation of the three functions.
**Decision:** Implementing code according to the approved plan.


## Code and Test Run Complete, 2026-12-12T16:40:54Z
**Student said:** "Please make sure guide-docs/guide-state.md and audit.md are up to date. Then run git add -A and check the staged files for keys with this one command, which prints file names only: git grep --cached -lE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_". Never open or search .env. If the command lists no files, show me the staged files, then commit with the message "Module 2: answers from the handbook"."
**Done:** Implemented all three functions (split_into_rules, search, found_rule_ids). All tests pass: pytest (6 passed, 1 skipped), build_index.py (Rules indexed: 12), ask.py with FIN-001 (cited correctly), ask.py with FIN-099 (no citation shown), check.py (8/8 PASS).
**Decision:** Proceeding to Finish stage - updating state, checking for keys, and committing.


## Finish, 2026-12-12T16:42:53Z
**Student said:** (Confirmed commit request)
**Done:** Updated guide-state.md and audit.md. Key check found no keys in staged files. Committed 21 files with message "Module 2: answers from the handbook" (commit df1f203).
**Decision:** Module 2 complete.
