# Requirements Verification Questions — Module 3a

## Question 1: How should the tool handle CSV parsing errors?
If `expense_claims.csv` is missing or corrupted, what should the tool do?

A. Return an empty list (the caller sees no claims, same as an employee with no claims)  
B. Raise an error that says the data file is missing or unreadable  
C. Log the error to stderr and return an empty list  
D. Other (please describe)

**Recommended:** B — The desk's operator should know if the data file is missing or corrupted, so raise an error. An employee with no claims and a broken data file are different problems.

[Answer]:B

---

## Question 2: What fields should be returned for each claim?
The CSV has 9 columns. Should the tool return all of them, or only some?

A. All 9 fields from the CSV exactly as they are  
B. All fields except `decided_by` (the auto-approval system's ID, not useful to employees)  
C. Only the fields employees care about: claim_id, expense_date, vendor, category, amount, status  
D. Other (please describe)

**Recommended:** A — Return all fields. Part 3b will decide what the AI model shows to the employee; the tool gives complete data. Dropping fields now means changing the tool later if the model needs them.

[Answer]:A

---

## Question 3: Should amounts be returned as numbers or strings?
The CSV has amounts as `650`, `4200`, etc. The JSON output can return them as numbers or as strings with units.

A. As numbers (integers): `{"amount": 650}`  
B. As strings with currency: `{"amount": "650 rupees"}`  
C. As numbers, with the tool description saying "amount in rupees"  
D. Other (please describe)

**Recommended:** C — Numbers, with the description saying "in rupees". That way the AI model can add, compare, or format amounts as it needs to. A string with units is harder to work with.

[Answer]:C

---

## Question 4: If an unknown employee (not in employees.csv) calls the tool, what happens?
The tests say E999 (unknown) should get an empty list, so they can call the tool. But should we check employees.csv at all?

A. Don't check employees.csv; return claims matching the asker_id from expense_claims.csv only  
B. Check employees.csv first; if the asker is not there, return an empty list  
C. Check employees.csv first; if the asker is not there, raise an error  
D. Other (please describe)

**Recommended:** A — Don't check employees.csv. The test says E999 gets an empty list, which means the tool looks in expense_claims.csv only. If there's no claim for that ID, the list is empty. Checking employees.csv adds an extra file read and raises the question "what if employees.csv is missing but expense_claims.csv is there?"

[Answer]:A

---

## Assumptions

1. **Data folder location**: The CSV files are in `data/` relative to the project root. The MCP server's working directory is the project root (set in `mcp_runtime.py`), so the tool will read `data/expense_claims.csv` using a relative path.

2. **CSV format is correct**: The CSV has a header row and the columns are in the order shown in the given file. We'll use Python's `csv.DictReader` so column order doesn't matter, only the header names.

3. **No concurrent writes**: The CSV files are read-only during a tool call. If another process writes to `expense_claims.csv` while this tool is reading it, the behavior is undefined, but that's a problem for the data layer, not this tool.

4. **Date format in CSV**: The CSV's `expense_date` and `submitted_on` are already in YYYY-MM-DD format, so the tool returns them as-is. No parsing or reformatting is needed.

5. **Status values**: The `status` field in the CSV can be "pending", "approved", or other values. The tool returns the status as-is; it doesn't filter by status.

6. **Empty tool input schema**: To ensure the model has no way to name an employee, the Pydantic input model will have no fields at all. It will be an empty class inheriting from `BaseModel`.
