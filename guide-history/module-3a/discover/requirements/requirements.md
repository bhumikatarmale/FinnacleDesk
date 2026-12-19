# Requirements — Module 3a: get_my_expense_claims

## Goal

Add a tool to the MCP server that returns an employee's own expense claims. The tool enforces data privacy: an employee sees only their own claims, never another employee's claims, no matter how they phrase their question. The tool learns who is asking from the system (the desk's runtime), not from the AI model.

## Functional Requirements

### FR1: Return the asker's claims only
The tool returns all expense claims for the employee who is asking, identified by their `employee_id` in the CSV. Claims from other employees are never returned.

**Test:** Call the tool as E017; it returns only EXP-0033 (E017's claim). Call it as E012; it returns only EXP-0027 and EXP-0031 (E012's claims).

### FR2: Sort claims newest first
Claims are sorted by `submitted_on` date, newest first, so the most recent claim appears first in the list.

**Test:** E012's claims come back as [EXP-0031, EXP-0027], because EXP-0031 was submitted on 2026-12-02 and EXP-0027 on 2026-11-21.

### FR3: Return all claim fields
Each claim includes all 9 fields from the CSV: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, `submitted_on`. Dates are in YYYY-MM-DD format. Amounts are integers (the number of rupees).

**Test:** A claim has all 9 keys. The `expense_date` field is a string like "2026-12-07". The `amount` field is an integer like 4200.

### FR4: Accept no input from the model
The tool has zero input parameters. The Pydantic input schema has no fields. This ensures the AI model has no way to request another employee's claims.

**Test:** The tool's `inputSchema` from `list_tools()` has an empty `properties` object.

### FR5: Return empty list for unknown employees
If the asker's `employee_id` is not in `expense_claims.csv`, return an empty JSON list `[]`. Do not check `employees.csv`.

**Test:** Call the tool as E999 (not in the CSV); it returns `[]`.

### FR6: Raise an error if the data file is missing
If `data/expense_claims.csv` does not exist or cannot be read, raise an error that says the file is missing or unreadable. This is different from an employee who has no claims.

**Test:** Rename the CSV file, call the tool, and check that the error message mentions the file.

## Guardrails (what must never happen)

### G1: The model must never choose the employee
The tool accepts no input that names or identifies an employee. The `asker_id` comes from the request's `_meta`, set by the desk's runtime in `mcp_runtime.py`. The AI model writes the tool's arguments, so giving it an input parameter would let it choose whose claims to retrieve. That would break the privacy guarantee.

**How code enforces this:** The tool's Pydantic input model is an empty class with no fields. The decorator and function signature take no arguments except `ctx: Context`. The tool reads `asker_id` with `getattr(ctx.request_context.meta, "asker_id", None)`, which the runtime sets and the model never sees.

### G2: A call without an asker must fail
If `request_context.meta` has no `asker_id`, the tool must raise an error that says the asker is missing. The tool must not guess, default to a test employee, or return all claims.

**How code enforces this:** After reading `asker_id` from meta, the tool checks `if asker_id is None` and raises a `ValueError` with a message like "No asker_id in request metadata."

### G3: No secrets printed to stdout
The MCP server talks to the desk over standard output using JSON-RPC. A single `print()` to stdout breaks the connection. All logging goes to standard error only.

**How code enforces this:** Use `logger.info()` or `logger.error()`, not `print()`. Python's logging writes to stderr by default.

## Out of Scope

- Filtering claims by status (approved, pending, etc.): the tool returns all claims for the asker.
- Checking `employees.csv` to validate the asker: the tool looks in `expense_claims.csv` only.
- Formatting amounts as currency strings: the tool returns amounts as integers; the AI model formats them.
- Pagination or limits: the tool returns all of the asker's claims. If an employee has hundreds of claims, all are returned.
