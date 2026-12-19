"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

import re
from datetime import date


def _normalize_vendor(vendor: str) -> str:
    """Normalize vendor name for duplicate detection.
    
    Trims leading/trailing spaces, reduces runs of internal spaces to one, then lowercases.
    "Cafe  Aroma " becomes "cafe aroma", matching "CAFE AROMA".
    """
    return re.sub(r"\s+", " ", (vendor or "").strip()).lower()


def decide_claim(claim: dict, rules: dict, earlier_claims: list[dict], today: date) -> dict:
    """Decide one confirmed claim with three rules.

    claim: employee_id, grade (a text such as "3", or "" if unknown), vendor,
           expense_date (YYYY-MM-DD), amount (rupees, a number).
    rules: {"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}
    earlier_claims: this employee's claims already on file, each with vendor and expense_date.
    today: the course's business date.

    The three rules, in this order:
    - FIN-001 meal limit: amount at or under the limit for the employee's grade passes.
    - FIN-003 deadline: an expense at most max_age_days old passes (30 days passes, 31 fails).
    - FIN-008 duplicate: refused if an earlier claim has the same vendor and date. Vendors match
      ignoring capitals and extra spaces ("Cafe  Aroma" is "CAFE AROMA"). Build a set of
      (vendor, date) pairs from earlier_claims, so each check is one lookup.

    Return {"decision": ..., "decided_by": ..., "checks": [...]}:
    - "refused" with decided_by "FIN-008" if a duplicate, else "FIN-003" if past the deadline;
    - "approved" with decided_by "AUTO-001" only if all three rules pass;
    - otherwise "manager_review" with decided_by "" (for example over the meal limit, or no
      limit known for the grade): anything not clearly fine goes to a person, never to approval.
    Each check is {"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}.
    """
    # Step 2: Parse the expense date
    expense_date = date.fromisoformat(claim["expense_date"])
    
    # Step 3: Build the duplicate detection set
    earlier_set = {
        (_normalize_vendor(earlier["vendor"]), earlier["expense_date"])
        for earlier in earlier_claims
    }
    
    checks = []
    
    # Step 4: FIN-001 meal limit check
    grade = claim["grade"]
    limit = rules["meal_limit"].get(grade)
    amount = claim["amount"]
    
    if limit is None:
        fin001_passed = False
        fin001_checked = f"no limit found for grade '{grade}'" if grade else "no limit found for empty grade"
    else:
        fin001_passed = amount <= limit
        fin001_checked = f"₹{amount:,.2f} against the grade {grade} limit of ₹{limit:,.2f}"
    
    checks.append({
        "rule_id": "FIN-001",
        "name": "Meal limit",
        "checked": fin001_checked,
        "passed": fin001_passed
    })
    
    # Step 5: FIN-003 deadline check
    age_days = (today - expense_date).days
    max_age = rules["max_age_days"]
    fin003_passed = age_days <= max_age
    
    checks.append({
        "rule_id": "FIN-003",
        "name": "Submission deadline",
        "checked": f"{claim['expense_date']} is {age_days} days old (limit: {max_age} days)",
        "passed": fin003_passed
    })
    
    # Step 6: FIN-008 duplicate check
    normalized_vendor = _normalize_vendor(claim["vendor"])
    is_duplicate = (normalized_vendor, claim["expense_date"]) in earlier_set
    
    checks.append({
        "rule_id": "FIN-008",
        "name": "Duplicate claim",
        "checked": f"duplicate found (vendor: {claim['vendor']}, date: {claim['expense_date']})" if is_duplicate else "no duplicate found",
        "passed": not is_duplicate
    })
    
    # Step 7: Determine decision and decided_by
    if is_duplicate:
        decision = "refused"
        decided_by = "FIN-008"
    elif not fin003_passed:
        decision = "refused"
        decided_by = "FIN-003"
    elif fin001_passed and fin003_passed:
        decision = "approved"
        decided_by = "AUTO-001"
    else:
        decision = "manager_review"
        decided_by = ""
    
    # Step 8: Return the result dict
    return {
        "decision": decision,
        "decided_by": decided_by,
        "checks": checks
    }
