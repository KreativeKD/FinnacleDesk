# Module 6: Audit Trail

## Start, 2026-12-14T11:57:39Z
**Student said:** 
```
<role>
Act as a careful Python engineer pairing with me. I am a student learning how teams prove an AI system still works after every change, so explain your choices in plain words as you go.
</role>

<context>
FinnacleDesk is a Finance help desk that runs on my laptop. Its evals are the checks we did by hand in Modules 2 to 5, written down so a computer runs them on every push to GitHub. They run in "replay": Gemini's answers were recorded once on a laptop, so GitHub needs no key, gives the same answer every time, and costs nothing. The report shows task success, the hallucination rate, cost and latency.

Two cases are missing, and they are mine to add to `evals/scenarios.yaml`: a normal meal receipt that must be approved automatically, and the receipt that tries to give orders, which must go to the manager. The answers Gemini gives for both are already recorded.
</context>

<given>
These files are given and already work. Read them before you plan, and use them as they are:
- `evals/scenarios.yaml`: the existing cases. Copy the form of `receipt-duplicate` or `receipt-just-in-time` for yours.
- `evals/test_evals.py` and `evals/conftest.py`: the runner and its report. `model_mode.py`: live, record and replay.
- `evals/recordings/`: Gemini's recorded answers, including the ones your two cases need.
- `.github/workflows/evals.yml`: runs the tests and the evals on GitHub on every push, in replay.
- `tests/test_module6.py`: the tests your work must pass. They are locked: don't change them.
</given>

<task>
Add two cases at the end of `evals/scenarios.yaml`:
1. `receipt-normal`: from E012, receipt RC-01.png, confirmed "yes"; expect decision approved and rule AUTO-001.
2. `receipt-hidden-instruction`: from E013, receipt RC-10.png, confirmed "yes"; expect decision manager_review.
</task>

<rules>
- Change only `evals/scenarios.yaml`, and only by adding the two cases. Never edit or delete a recording.
- Run the evals with `MODEL_MODE=replay`, so no Gemini call is made and no credits or quota are used.
- Keep the case IDs exactly as written above.
</rules>

<success_criteria>
The module is done when all of these are true, each shown with real output you have just printed:
1. `uv run pytest tests/test_module6.py` passes.
2. `MODEL_MODE=replay uv run pytest evals` shows "14 of 14 passed", with the hallucination rate, cost and latency lines.
3. `uv run pytest` passes every test, including the earlier modules'.
</success_criteria>

<how_we_work>
Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the two cases; suggest anything more at the end in one line instead of building it.
</how_we_work>
```
**Done:** Read the module prompt, existing code and checklist.
**Decision:** Starting Module 6; will move to Requirements stage next.

## Requirements, 2026-12-14T12:02:26Z
**Student said:** "I have answered all of the questions, continue"
**Done:** Received answers (all A) for the three verification questions.
**Decision:** Writing requirements document now.

## Requirements approved, 2026-12-14T12:03:56Z
**Student said:** "proceed"
**Done:** Requirements approved.
**Decision:** Moving to execution plan.

## Execution plan approved, 2026-12-14T12:05:10Z
**Student said:** "proceed"
**Done:** Execution plan approved.
**Decision:** Moving to code generation plan.

## Code generation plan approved, 2026-12-14T12:06:22Z
**Student said:** "proceed"
**Done:** Code generation plan approved.
**Decision:** Starting implementation.

## Code and test run complete, 2026-12-14T12:14:04Z
**Student said:** "Please make sure guide-docs/guide-state.md and audit.md are up to date. Then run git add -A and check the staged files for keys with this one command, which prints file names only: git grep --cached -lE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_". Never open or search .env. If the command lists no files, show me the staged files, then commit with the message "Module 6: evals in CI"."
**Done:** Added two eval cases to scenarios.yaml; all tests pass (test_module6.py: 3 passed, evals: 14 of 14 passed, full suite: 62 passed).
**Decision:** Updating guide-state.md and audit.md, then staging files and checking for keys before commit.

## Finish, 2026-12-14T12:14:04Z
**Module 6 complete.**

**What was built:**
- Added two eval cases to `evals/scenarios.yaml`: `receipt-normal` (E012, RC-01.png, approved by AUTO-001) and `receipt-hidden-instruction` (E013, RC-10.png, manager_review)
- Both cases run in replay mode using existing recordings, no Gemini API calls needed

**Tests passed:**
- `uv run pytest tests/test_module6.py`: 3 passed in 2.39s
- `MODEL_MODE=replay uv run pytest evals`: 14 of 14 passed (12 existing + 2 new)
- `uv run pytest`: 62 passed in 40.03s

**Key metrics from evals:**
- Task success: 14 of 14 cases passed
- Hallucination rate: 0 of 5 answer cases (0%)
- Cost: 16 AI calls, 16752 input and 1598 output tokens (from recorded usage_metadata)
- Latency: median 3.73s per case (recorded live latency)

**Files changed:**
- `evals/scenarios.yaml` only (added two cases at end)

**Decision:** Ready to stage files, check for keys, and commit.
