# Code Generation Plan: Module 4 — decide_claim()

## File: claim_rules.py

### Step 1: Add helper function to normalize vendor names
- [x] Write `_normalize_vendor(vendor: str) -> str` function
- [x] Trim leading/trailing spaces, reduce internal space runs to one, lowercase
- [x] Add docstring explaining the normalization for duplicate detection

### Step 2: Parse the expense date
- [x] Inside `decide_claim()`, parse `claim["expense_date"]` using `date.fromisoformat()`
- [x] Store as `expense_date` variable

### Step 3: Build the duplicate detection set
- [x] Create a set of `(normalized_vendor, expense_date)` tuples from `earlier_claims`
- [x] For each claim in earlier_claims, normalize the vendor and pair with its expense_date
- [x] Store as `earlier_set` variable

### Step 4: Implement FIN-001 meal limit check
- [x] Look up `rules["meal_limit"].get(claim["grade"])` to find the limit
- [x] If no limit found, create check with `passed=False` and appropriate "checked" message
- [x] If limit found, compare `claim["amount"] <= limit`
- [x] Create check dict with rule_id="FIN-001", name="Meal limit", checked string with amount/limit/grade, passed bool
- [x] Store in checks list

### Step 5: Implement FIN-003 deadline check
- [x] Calculate age: `(today - expense_date).days`
- [x] Compare `age <= rules["max_age_days"]`
- [x] Create check dict with rule_id="FIN-003", name="Submission deadline", checked string with dates and age, passed bool
- [x] Append to checks list

### Step 6: Implement FIN-008 duplicate check
- [x] Normalize the claim's vendor
- [x] Check if `(normalized_vendor, claim["expense_date"])` is in `earlier_set`
- [x] Create check dict with rule_id="FIN-008", name="Duplicate claim", checked string explaining if duplicate found, passed bool
- [x] Append to checks list

### Step 7: Determine decision and decided_by
- [x] If FIN-008 failed (duplicate): decision="refused", decided_by="FIN-008"
- [x] Else if FIN-003 failed (deadline): decision="refused", decided_by="FIN-003"
- [x] Else if all three checks passed: decision="approved", decided_by="AUTO-001"
- [x] Else (FIN-001 failed or no limit): decision="manager_review", decided_by=""

### Step 8: Return the result dict
- [x] Return `{"decision": decision, "decided_by": decided_by, "checks": checks}`

### Step 9: Remove the NotImplementedError line
- [x] Delete the `raise NotImplementedError(...)` line from the function body
