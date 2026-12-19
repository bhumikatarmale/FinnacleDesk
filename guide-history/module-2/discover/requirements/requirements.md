# Requirements - Module 2: RAG over the Handbook

## Goal

Implement three functions so FinnacleDesk can answer Finance policy questions from the company handbook using retrieval-augmented generation (RAG). The desk searches for relevant rules, gives them to Gemini as context, and shows only real rules as sources—never made-up rule IDs like FIN-099.

## Functional Requirements

### FR1: Split Handbook into Rules
The `split_into_rules(text)` function in `build_index.py` must parse the handbook markdown and return one passage per rule.

**What it does:** Uses the given `RULE_ID_PATTERN` regex to find rule headings (like `### **FIN-001 Meals**`). Each rule's text starts after its heading and runs until the next ### heading (or end of handbook). No rule should swallow the next one.

**Returns:** A list of dicts in handbook order, each with:
- `rule_id`: the ID from the heading (e.g., "FIN-001")
- `title`: the title from the heading (e.g., "Meals")  
- `text`: the rule's content (from end of heading to next heading), whitespace trimmed
- `full_content`: `f"{rule_id} {title}\n\n{text}"` - this is what gets embedded

**Test:** `test_the_handbook_splits_into_its_12_rules()` checks we get 12 rules with valid IDs. `test_each_rule_has_its_id_title_and_text()` verifies FIN-001 has title "Meals", contains "2,500" (the limit) but doesn't contain "FIN-003" (the next rule), proving rules don't overlap.

---

### FR2: Search for Closest Passages
The `search(question)` function in `handbook_search.py` must find the TOP_K (5) handbook passages closest to the question by meaning, using vector similarity.

**What it does:**
1. Convert the question to a vector using the given `embed_question()` function
2. Open the ChromaDB collection using the given `open_collection()` function  
3. Query the collection for the TOP_K closest passages (using cosine distance)
4. Calculate a score for each passage: `score = 1 - distance`, clamped to [0, 1]
5. Return passages best-first (highest score first)

**Returns:** A list of dicts (up to TOP_K), each with:
- `rule_id`, `title`, `text`, `source`: from the passage's metadata
- `score`: how close it is to the question, from 0 (unrelated) to 1 (identical meaning)

**Why scores matter:** The handler uses the top score to decide confidence level. A score of 0.7+ means "verified" (strong match), lower means "partial" (weak match).

**Test:** `test_the_closest_rule_comes_first()` verifies the fake embedder points to FIN-003 and that rule comes first with score > 0.99. `test_passages_are_best_first_with_all_their_fields()` checks scores are descending, in [0, 1], and all required fields are present.

---

### FR3: Filter Out Made-Up Rule IDs
The `found_rule_ids(reply, passages)` function in `handbook_search.py` must extract rule IDs from Gemini's reply, keeping only those that the search actually found.

**What it does:**
1. Scan the reply for all rule IDs using the RULE_ID pattern (`[A-Z]+-\d{3}`)
2. Match case-insensitively (so "fin-001", "FIN-001", "Fin-001" all match)
3. Keep only IDs that appear in the passages list (by checking passages' `rule_id` fields, case-insensitive)
4. Return in the order the reply first mentions them, deduplicated (each ID appears once)

**Why this matters:** Gemini might hallucinate rule IDs like FIN-099 that don't exist. The finance team must only see citations for real rules, so they can verify the answer against the actual handbook.

**No AI call:** This is plain Python string processing—no calls to Gemini or any AI.

**Test:** `test_only_rule_ids_the_search_found_are_kept()` gives a reply mentioning FIN-099, FIN-001 (twice). The search only found FIN-001 and FIN-003, so the result is `["FIN-001"]` only. `test_a_made_up_rule_is_never_shown_as_a_source()` runs through the full handler and verifies FIN-099 doesn't appear in citations.

---

## Guardrails

### G1: Rules Don't Overlap
Each rule's text must stop at the next rule's heading, so no rule swallows another's content.

**How enforced:** The splitting logic finds all headings, then slices the text between consecutive headings.

**Test:** `test_each_rule_has_its_id_title_and_text()` checks FIN-001's text doesn't contain "FIN-003" (which comes next).

---

### G2: Scores Stay in Valid Range
Scores must be between 0 and 1, never negative or above 1.

**How enforced:** After calculating `1 - distance`, clamp the result: `max(0, min(1, score))`.

**Test:** `test_passages_are_best_first_with_all_their_fields()` asserts `all(0.0 <= s <= 1.0 for s in scores)`.

---

### G3: Only Real Rule IDs Become Sources
A rule ID that the search didn't find must never appear in the citations list, even if Gemini mentions it.

**How enforced:** `found_rule_ids()` filters the reply's IDs against the passages' IDs before returning.

**Test:** `test_a_made_up_rule_is_never_shown_as_a_source()` verifies that when Gemini mentions FIN-099 (made-up) and FIN-001 (found), only FIN-001 appears in citations.

---

### G4: No Changes to Given Code
The download, cleaning, embedding and storage in `build_index.py`; the `open_collection()` and `embed_question()` helpers in `handbook_search.py`; and all of `handler.py`, `main.py`, `ui/`, and `tests/test_module2.py` must remain unchanged.

**How enforced:** Code review during Execution Plan and Code Generation Plan stages.

**Test:** Manual inspection—no changes to those files.

---

### G5: ChromaDB Version Pinned
The `chromadb` version stays at 1.5.9 as specified in `pyproject.toml`.

**How enforced:** Don't modify dependency versions.

**Test:** Check `pyproject.toml` remains unchanged.

---

## Success Criteria

The module is complete when:

1. **All unit tests pass:** `uv run pytest tests/test_module2.py` shows all tests passed (the `live` test is skipped unless `RUN_LIVE=1`)

2. **Index builds successfully:** `uv run build_index.py` ends with "Rules indexed: 12"

3. **Real question works with citations:** `uv run ask.py "What is my meal limit?" --as E012` returns a reply citing FIN-001, and the citations list contains only FIN-001 or other rules the reply mentions

4. **Made-up rules don't appear:** `uv run ask.py "What does rule FIN-099 say?" --as E012` shows no citation for FIN-099 (since it doesn't exist)

5. **All system checks pass:** `uv run check.py` shows PASS for every line
