# Requirements Verification Questions: Module 4

## Question 1: What happens when a claim has multiple failures?

For example, a claim that is both a duplicate (FIN-008) and past the deadline (FIN-003). The tests show that the duplicate wins, but should all three checks still run and be recorded?

- **A. Run all three checks and record each result, then pick the first failure in order (FIN-008 beats FIN-003).** *(Recommended: gives a complete audit trail showing every rule that was checked.)*
- B. Stop at the first failure and don't check the rest.
- C. Only record the winning failure.
- D. Other (please describe).

[Answer]: A

---

## Question 2: How should vendor names be normalized for duplicate detection?

The docstring says "ignoring capitals and extra spaces". What exactly does "extra spaces" mean?

- **A. Trim leading/trailing spaces, then reduce runs of internal spaces to one space, then lowercase.** *(Recommended: "Cafe  Aroma " becomes "cafe aroma", matching "CAFE AROMA".)*
- B. Remove all spaces entirely and lowercase.
- C. Only trim leading/trailing, then lowercase.
- D. Other (please describe).

[Answer]: A

---

## Question 3: What should the "checked" field say for each rule?

Each check records what was compared. What level of detail?

- A. Just the rule name, no values.
- **B. The specific values being compared, in plain English.** *(Recommended: "₹2,600 against the grade 3 limit of ₹2,500" for FIN-001.)*
- C. Full claim JSON.
- D. Other (please describe).

[Answer]: B

---

## Question 4: When a grade has no limit on the rule card, what does the FIN-001 check record?

For example, `grade=""` or `grade="4"` when only 1, 2, 3 have limits.

- **A. Mark the check as "passed: False" with checked showing "no limit found for grade X".** *(Recommended: makes it clear why it went to manager review.)*
- B. Skip the FIN-001 check entirely.
- C. Use a default limit.
- D. Other (please describe).

[Answer]: A

---

## Question 5: How should dates be parsed from the expense_date string?

The claim has expense_date as a string in "YYYY-MM-DD" format. How do we convert it for comparison?

- **A. Use `datetime.date.fromisoformat(expense_date)` to parse the string.** *(Recommended: standard library function for ISO 8601 dates.)*
- B. Parse manually with strptime.
- C. Compare as strings (this violates the rule about comparing as dates).
- D. Other (please describe).

[Answer]: A

---

## Question 6: What's the exact age calculation for FIN-003?

"30 days passes, 31 fails" — does this mean the claim's age is `(today - expense_date).days`?

- **A. Yes: age = (today - expense_date).days. If age <= max_age_days (30), it passes.** *(Recommended: 30 days old means exactly 30, which passes.)*
- B. Use business days instead of calendar days.
- C. Count from submission date, not expense date.
- D. Other (please describe).

[Answer]: A

---

## Assumptions

Based on the tests and docstring, I'm assuming:

1. **The three rules always run in order FIN-001, FIN-003, FIN-008** and all checks are recorded.
2. **Decision priority:** If FIN-008 fails (duplicate), that's the decided_by even if FIN-003 also failed. If FIN-003 fails and no duplicate, FIN-003 is decided_by. Only if all three pass does it become "approved" with decided_by "AUTO-001".
3. **Manager review gets empty decided_by**: When something goes to manager review (over limit, no limit for grade), decided_by is "" (empty string).
4. **The rule card structure** is as shown in `data/rule_card.csv`: grades 1, 2, 3 with limits 1500, 2000, 2500, and max_age_days is 30.
5. **Earlier claims list** is the claims already on file for this employee, as returned by `claims_store.get_claims_for()`, which includes vendor and expense_date fields.
