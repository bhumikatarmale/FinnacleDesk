# Code Generation Plan — Module 3a

## Step 1: Read the expense claims CSV to confirm structure
- [x] Read `data/expense_claims.csv` and verify it has the 9 expected columns
- [x] Check that dates are in YYYY-MM-DD format and amounts are numeric

## Step 2: Write the CSV reader helper function
- [x] Add `_read_expense_claims()` function that:
  - Opens `data/expense_claims.csv` using `csv.DictReader`
  - Reads all rows into a list of dictionaries
  - Raises a clear error if the file is missing or unreadable
  - Returns the list of claim dictionaries

## Step 3: Write the empty Pydantic input model
- [x] Add `GetMyExpenseClaimsInput` class that:
  - Inherits from `BaseModel`
  - Has no fields (empty class body with just `pass`)
  - Has a docstring saying "No inputs: the model cannot choose the employee"

## Step 4: Write the get_my_expense_claims tool function
- [x] Add the function signature: `def get_my_expense_claims(ctx: Context) -> str:`
- [x] Add the `@mcp.tool()` decorator above it
- [x] Write the docstring for the AI model that describes:
  - What it returns (JSON list of the asker's expense claims)
  - Each field and its format (dates as YYYY-MM-DD, amounts as integers in rupees)
  - That it takes no input
  - That claims come newest first
- [x] Read the asker with `asker_id = getattr(ctx.request_context.meta, "asker_id", None)`
- [x] Check if `asker_id is None` and raise `ValueError("No asker_id in request metadata")` if so
- [x] Log the call with `logger.info("get_my_expense_claims called by %s", asker_id)`
- [x] Call `_read_expense_claims()` to get all claims
- [x] Filter to keep only claims where `claim["employee_id"] == asker_id`
- [x] Sort the filtered claims by `submitted_on` date, newest first (reverse chronological)
- [x] Convert the `amount` field from string to integer for each claim
- [x] Return `json.dumps(claims, ensure_ascii=False)`

## Step 5: Run the locked tests
- [x] Run `uv run pytest tests/test_module3a.py`
- [x] Check that all tests pass
- [x] If any fail, fix the issue and re-run

## Step 6: Check if tools_check.py exists
- [x] Check if `tools_check.py` exists in the project root
- [x] If it doesn't exist, create it as a script that:
  - Takes `--as EMPLOYEE_ID` argument
  - Calls `get_my_expense_claims` via the MCP runtime
  - Prints the claims in a readable format

## Step 7: Run the tools_check tests
- [x] Run `uv run tools_check.py --as E017`
- [x] Verify output shows only EXP-0033
- [x] Run `uv run tools_check.py --as E012`
- [x] Verify output shows only EXP-0027 and EXP-0031

## Step 8: Run check.py and fix any issues
- [x] Run `uv run check.py`
- [x] If any line fails, fix the issue (linting, formatting, etc.)
- [x] Re-run until all lines pass
