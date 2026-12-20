# G.U.I.D.E. Audit Trail: Module 6

## Start, 2026-12-20T12:38:28Z
**Student said:** "<session_context>
Only the last <session_context> block is current; it remains current until a later block supersedes it.
The current model is Claude Sonnet 4.5.
</session_context>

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

</how_we_work>"
**Done:** Read the existing code and structure
**Decision:** Moving to Requirements stage

## Requirements, 2026-12-20T12:44:13Z
**Student said:** "I've answered all the questions. Please continue."
**Done:** Wrote requirements.md based on the student's answers (all option A)
**Decision:** Waiting for approval of requirements.md

## Requirements approval, 2026-12-20T12:46:52Z
**Student said:** "Approve and continue"
**Done:** Requirements approved
**Decision:** Moving to Execution plan

## Execution plan, 2026-12-20T12:47:29Z
**Student said:** "Approve and continue"
**Done:** Wrote execution-plan.md
**Decision:** Moving to Code generation plan

## Code generation plan, 2026-12-20T12:48:14Z
**Student said:** "Approve and continue"
**Done:** Wrote code-generation-plan.md
**Decision:** Moving to Code and test run

## Code and test run, 2026-12-20T12:50:35Z
**Student said:** "Approve and continue"
**Done:** Added two cases to evals/scenarios.yaml; all tests pass
**Decision:** Moving to Finish

## Finish, 2026-12-20T12:49:18Z
**Student said:** "Approve and continue"
**Done:** Module 6 complete. Added two eval cases: receipt-normal (E012, RC-01.png, automatic approval by AUTO-001) and receipt-hidden-instruction (E013, RC-10.png, manager review). All 14 eval cases pass in replay mode with 0% hallucination rate. All 62 project tests pass.
**Decision:** Ready for commit after key check and student approval
