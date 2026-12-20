# Requirements: Module 4 — decide_claim()

## Goal

Fill in `decide_claim()` in `claim_rules.py` to decide whether a confirmed expense claim is approved, refused, or needs manager review. The function applies three finance rules in plain Python: no AI call, no files, no database, no clock. This keeps the decision logic testable and impossible to manipulate.

## Functional Requirements

### FR1: Check meal limit by employee grade (FIN-001)

The claim amount must be at or under the meal limit for the employee's grade. Grades 1, 2, and 3 have limits of ₹1,500, ₹2,000, and ₹2,500 respectively (read from the rules dict). If the grade has no known limit (empty string, or not in the rules), the check fails and the claim goes to manager review. The check records what was compared: the amount and limit in rupees with the grade.

**Test:** `uv run pytest tests/test_module4.py::test_exactly_at_the_meal_limit_passes` and `::test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`

### FR2: Check the 30-day deadline (FIN-003)

The expense date must be at most 30 calendar days old (today minus the expense date, in days). An expense exactly 30 days old passes; 31 days old is refused. Parse the expense_date string ("YYYY-MM-DD") to a date object using `date.fromisoformat()`. Compare using date arithmetic: `(today - expense_date).days <= max_age_days`. The check records the expense date, today's date, and the age in days.

**Test:** `uv run pytest tests/test_module4.py::test_thirty_days_old_passes` and `::test_thirty_one_days_old_is_refused_by_fin_003`

### FR3: Check for duplicates (FIN-008)

The claim is a duplicate if the employee has an earlier claim with the same vendor and expense date. Vendor matching ignores case and extra spaces: normalize by trimming leading/trailing spaces, reducing runs of internal spaces to one, then lowercasing. Build a set of (normalized_vendor, date) pairs from earlier_claims once, so each lookup is fast. The check records whether a duplicate was found.

**Test:** `uv run pytest tests/test_module4.py::test_a_duplicate_is_refused_by_fin_008` and `::test_same_vendor_on_another_day_is_not_a_duplicate`

### FR4: Return decision and audit trail

All three checks always run and are recorded in order: FIN-001, FIN-003, FIN-008. Each check has rule_id, name, checked (the values compared in plain English), and passed (True/False). The function returns `{"decision": ..., "decided_by": ..., "checks": [...]}`.

- **"refused"** if FIN-008 fails (duplicate takes priority), or FIN-003 fails (deadline).
- **"approved"** with decided_by "AUTO-001" only if all three checks pass.
- **"manager_review"** with decided_by "" (empty string) for anything not clearly fine: amount over the limit, or no limit found for the grade.

**Test:** `uv run pytest tests/test_module4.py::test_a_claim_that_passes_all_three_rules_is_approved` and `::test_a_duplicate_wins_over_the_deadline`

## Guardrails

**G1: Pure function — no AI, files, database, or clock**

Everything `decide_claim()` needs arrives as arguments. This isolation makes the logic testable with no setup, and impossible to manipulate with prompt injection or file tampering. A claim's fate depends only on the rules, the facts, and the code.

**How enforced:** The function signature takes claim, rules, earlier_claims, and today as arguments. No imports of requests, LLM clients, file I/O, or datetime.now() inside the function.

**G2: Anything unclear goes to manager review, never to approval**

If a grade has no limit, the system doesn't guess or default: it sends the claim to a person. Automatic approval happens only when every rule clearly passes.

**How enforced:** When FIN-001 finds no limit for the grade, mark that check as failed and return "manager_review" with decided_by "".

**G3: Duplicate detection is case-insensitive and space-tolerant**

Employees might type "Cafe Aroma", "CAFE AROMA", or "Cafe  Aroma " (with extra spaces). The duplicate check treats all three as the same vendor, so a duplicate is always caught.

**How enforced:** Normalize vendor names (trim, reduce internal space runs to one space, lowercase) before comparing. Build the duplicate set with normalized names.

## Testing

- **Unit tests:** `uv run pytest tests/test_module4.py` (11 tests, all must pass).
- **Integration test:** `uv run ask.py --receipt receipts/RC-14.png --as E012`, then `uv run ask.py "Yes, file it" --as E012` returns "Approved automatically (AUTO-001)".
- **Linting:** `uv run check.py` passes every line.
- **Regression:** `uv run pytest` passes all tests from earlier modules.
