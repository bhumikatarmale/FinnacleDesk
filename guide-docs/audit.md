# G.U.I.D.E. Audit Trail — Module 3a

## Start, 2026-12-19T10:42:01Z
**Student said:** 
```
<session_context>
Only the last <session_context> block is current; it remains current until a later block supersedes it.
The current model is Claude Sonnet 4.5.
</session_context>

<role>

Act as a careful Python engineer pairing with me. I am a student learning how AI agents use tools, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Its chat page sends every message to `handle(message, asker)` in `handler.py`. Modules 1 and 2 already work: the desk answers Finance rule questions from the handbook and cites the rule ID.

In this module the desk gets its first tool for private data: an employee's own expense claims. A bank or a finance team cares about one thing above all here: an employee must never see someone else's claims, however the question is worded. That is why the tool must learn who is asking from the system, never from the AI model, which only writes the tool's arguments.

This is part 3a. Part 3b, later, builds the agent that decides when to call this tool. Until then the chat page can't use this tool, so check it with the commands in the success criteria, not in the chat page.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `finnacle_mcp_server/server.py`: an MCP server built with FastMCP. Its `search_handbook` tool is the pattern to follow: how a tool is declared, how its description is written, and how it reads who is asking.

- `mcp_runtime.py`: opens a fresh connection to the MCP server for each message and passes who is asking in the request's `_meta`. You don't need to change it.

- `tests/test_module3a.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

- `data/expense_claims.csv` and `data/employees.csv`: synthetic claims and staff.

</given>

<task>

Add one tool to `finnacle_mcp_server/server.py`: `get_my_expense_claims`. It returns the claims of the employee who is asking, newest first, as JSON.

</task>

<rules>

- Read the asker inside the tool with `getattr(ctx.request_context.meta, "asker_id", None)`. The meta is an object, not a dictionary. If there is no asker, raise an error that says so.

- Give the tool no inputs at all, so the model has no way to name an employee. Check that with a Pydantic model that accepts no fields.

- Write the tool's description for the AI model: what it returns, each field and its format (dates as YYYY-MM-DD, amounts in rupees), and that it takes no input.

- Log to standard error only. The MCP server talks to the desk over standard output, so a single print breaks the connection.

- Use the library versions already pinned in `pyproject.toml`: `mcp` 1.30.0. If you think a version is wrong, check PyPI rather than your memory, because these versions are newer than most training data.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module3a.py` passes.

2. `uv run tools_check.py --as E017` lists EXP-0033 and no claim of any other employee.

3. `uv run tools_check.py --as E012` lists only E012's claims.

4. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the tool; suggest anything more at the end in one line instead of building it.

</how_we_work>
```

**Done:** Read guide-history, existing code (server.py, mcp_runtime.py, tests), and data files. Created guide-state.md and audit.md.

**Decision:** Starting Requirements stage. Moving to questions file next.

## Requirements, 2026-12-19T10:53:03Z
**Student said:** "I've answered all the questions. Please continue."

**Done:** Received answers: B (raise error on missing CSV), A (all 9 fields), C (amounts as numbers), A (no employees.csv check).

**Decision:** Writing requirements.md now.

## Requirements Approval, 2026-12-19T10:55:06Z
**Student said:** "Approve and continue"

**Done:** Requirements approved.

**Decision:** Moving to Execution plan stage.

## Execution Plan Approval, 2026-12-19T10:56:03Z
**Student said:** "Approve and continue"

**Done:** Execution plan approved.

**Decision:** Moving to Code generation plan stage.

## Code Generation Plan Approval, 2026-12-19T10:57:18Z
**Student said:** "Approve and continue"

**Done:** Code generation plan approved.

**Decision:** Starting code implementation.

## Code and Test Run Approval, 2026-12-19T11:04:37Z
**Student said:** "Approve and continue"

**Done:** All tests passed. Moving to Finish stage.

**Decision:** Writing Finish entry in audit.md and updating guide-state.md.

## Finish, 2026-12-19T11:04:58Z
**Student said:** (Approved code and test run, completed manual checks from student guide)

**Done:** 
- Added `get_my_expense_claims` tool to `finnacle_mcp_server/server.py`
- Tool reads asker from `ctx.request_context.meta.asker_id`, never from model input
- Tool has zero input parameters (empty Pydantic model)
- Tool returns all 9 claim fields as JSON, amounts as integers, dates as YYYY-MM-DD
- Claims sorted newest first by `submitted_on` date
- Error raised if asker_id is None or if CSV file is missing
- All 7 locked tests pass
- tools_check.py verified: E017 sees only EXP-0033, E012 sees only EXP-0031 and EXP-0027
- check.py passed all 8/8 checks

**Decision:** Module 3a complete. Ready for commit when student provides message.
