# Execution Plan — Module 3a

## Files to Change

### 1. `finnacle_mcp_server/server.py`
Add the `get_my_expense_claims` tool after the existing `search_handbook` tool. This is the only application file that changes.

**What I'll add:**
- An empty Pydantic input model `GetMyExpenseClaimsInput` with no fields
- A helper function `_read_expense_claims()` that reads and parses `data/expense_claims.csv`, returning a list of dictionaries
- The tool function `get_my_expense_claims(ctx: Context)` decorated with `@mcp.tool()`

**Why these pieces:**
- The empty input model enforces FR4 (no inputs) and G1 (model can't choose the employee)
- The helper function separates CSV reading from the tool logic, making it easier to test and understand
- The tool function reads the asker from `ctx.request_context.meta`, filters claims, sorts them newest first, converts amounts to integers, and returns JSON

## Tests to Run

### From the success criteria:
1. `uv run pytest tests/test_module3a.py` — The locked tests cover all functional requirements
2. `uv run tools_check.py --as E017` — Verify E017 sees only EXP-0033
3. `uv run tools_check.py --as E012` — Verify E012 sees only their two claims
4. `uv run check.py` — Linting and code quality checks

### What each test verifies:
- **test_the_tool_exists**: The MCP server exposes the tool (basic registration)
- **test_an_employee_sees_only_their_own_claims**: FR1, the core privacy guarantee
- **test_claims_come_newest_first**: FR2, sorting by `submitted_on`
- **test_each_claim_has_the_described_fields**: FR3, all 9 fields with correct format
- **test_the_tool_takes_no_inputs**: FR4 and G1, empty input schema
- **test_a_call_with_no_asker_is_refused**: G2, error when asker is missing
- **test_an_unknown_employee_gets_no_claims**: FR5, empty list for E999

## What I Will Not Do

- **Don't change the locked test file** `tests/test_module3a.py` or any other given file
- **Don't add filtering by status** (approved, pending, etc.) — out of scope per requirements
- **Don't check employees.csv** — the tool looks in expense_claims.csv only, per your answer to Question 4
- **Don't add pagination or limits** — out of scope per requirements
- **Don't create tools_check.py** — I'll check if it exists; if not, I'll create it as a simple test script

## Order of Work

1. Read `data/expense_claims.csv` to confirm the structure matches what I expect
2. Write the helper function `_read_expense_claims()` that reads and parses the CSV
3. Write the empty Pydantic input model
4. Write the `get_my_expense_claims` tool function following the `search_handbook` pattern
5. Run the tests and fix any failures
6. Run `check.py` and fix any linting issues
