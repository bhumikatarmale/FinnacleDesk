# Execution Plan - Module 2

## Files to Change

### 1. `build_index.py` - `split_into_rules()` function
**What changes:** Fill in the body of `split_into_rules(text)` (currently raises `NotImplementedError`).

**Why:** This function parses the cleaned handbook markdown into individual rule passages. The rest of the pipeline (download, clean, embed, store) already works—we just need to split the text into the structure ChromaDB expects.

**What stays the same:**
- All imports and constants (including `RULE_ID_PATTERN`)
- `download_handbook()`, `clean_markdown()`, `embed_passages()`, `build_index()`, and `main()`
- The ChromaDB setup and storage logic

**What I'll add:**
- Use `RULE_ID_PATTERN.finditer()` to find all rule headings and their positions
- Extract rule_id and title from each match
- Slice the text between consecutive headings to get each rule's content
- Build the dict for each rule with rule_id, title, text, and full_content
- Return the list of rule dicts

---

### 2. `handbook_search.py` - `search()` function
**What changes:** Fill in the body of `search(question)` (currently raises `NotImplementedError`).

**Why:** This function performs the vector similarity search—the "retrieval" part of RAG. It finds which rules are closest in meaning to the question.

**What stays the same:**
- All imports, constants, and helper functions
- `open_collection()` and `embed_question()` - these are given
- `found_rule_ids()` function signature (I'll implement it separately)
- The `_fix_windows_stream_limit()` helper

**What I'll add:**
- Call `embed_question(question)` to get the question vector
- Call `open_collection()` to get the ChromaDB collection
- Query the collection with the question vector, requesting TOP_K results
- Extract distances and metadata from the query results
- Calculate score = 1 - distance for each result, clamped to [0, 1]
- Build and return the list of passage dicts with all required fields

---

### 3. `handbook_search.py` - `found_rule_ids()` function
**What changes:** Fill in the body of `found_rule_ids(reply, passages)` (currently raises `NotImplementedError`).

**Why:** This function prevents hallucinated citations. It filters Gemini's reply to show only rule IDs that the search actually found, ensuring the finance team can verify every source.

**What stays the same:**
- All imports and the RULE_ID regex pattern
- No changes to other functions in the file

**What I'll add:**
- Extract all rule IDs from the reply using `RULE_ID.findall(reply)`
- Build a set of found rule IDs from passages (case-insensitive comparison)
- Filter the reply's IDs to keep only those in the found set
- Return the filtered list in order of first appearance, deduplicated

---

## Tests to Write

**No new tests.** The locked test file `tests/test_module2.py` already contains all the tests needed:
- `test_the_handbook_splits_into_its_12_rules()` - checks 12 rules with valid IDs
- `test_each_rule_has_its_id_title_and_text()` - verifies FIN-001 structure and boundaries
- `test_the_closest_rule_comes_first()` - checks search returns best match first
- `test_passages_are_best_first_with_all_their_fields()` - validates scores and sorting
- `test_only_rule_ids_the_search_found_are_kept()` - filters made-up IDs
- `test_a_made_up_rule_is_never_shown_as_a_source()` - end-to-end citation test
- `test_live_the_meal_question_finds_fin_001()` - live test (skipped unless RUN_LIVE=1)

---

## Tests to Run

After implementing the three functions, I will run:

1. **`uv run pytest tests/test_module2.py`** - All unit tests must pass (live test skipped)
2. **`uv run build_index.py`** - Must end with "Rules indexed: 12"
3. **`uv run ask.py "What is my meal limit?" --as E012`** - Should cite FIN-001 with valid citations
4. **`uv run ask.py "What does rule FIN-099 say?" --as E012`** - Should show no citation for FIN-099
5. **`uv run check.py`** - All checks must show PASS

---

## What I Will NOT Do

- Change the download, cleaning, embedding or storage logic in `build_index.py`
- Modify `open_collection()` or `embed_question()` in `handbook_search.py`
- Change `handler.py`, `main.py`, or any files in `ui/`
- Modify `tests/test_module2.py` (it's locked)
- Change the ChromaDB version (stays at 1.5.9)
- Add logging that prints or exposes API keys
- Add extra features beyond the three required functions

---

## Work Estimate

This is **one unit of work with three small functions**:
- `split_into_rules()`: ~20 lines (regex matching, text slicing, dict building)
- `search()`: ~15 lines (call helpers, query ChromaDB, calculate scores)
- `found_rule_ids()`: ~10 lines (regex matching, filtering, deduplication)

Total: ~45 lines of code implementing RAG components: parsing, retrieval, and citation filtering.
