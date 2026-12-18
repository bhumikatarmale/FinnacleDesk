# Code Generation Plan - Module 2

## Implementation Steps

### Step 1: Implement split_into_rules() - Find all rule headings
- [x] Use `RULE_ID_PATTERN.finditer(text)` to find all matches in the handbook text
- [x] Each match gives us the rule ID (group 1), title (group 2), and the starting position
- [x] Store all matches in a list so we can process them in order

**Why finditer:** It returns match objects with both the captured groups (ID and title) and the position in the text where each heading appears. We need positions to know where each rule's text starts and ends.

---

### Step 2: Implement split_into_rules() - Extract each rule's text
- [x] Loop through the list of matches
- [x] For each rule, the text starts after its heading (at `match.end()`)
- [x] The text ends at the next rule's heading (the next match's `match.start()`), or at the end of the handbook if it's the last rule
- [x] Extract that slice of text and strip whitespace

**Why slicing:** Each rule owns the text from the end of its heading to the start of the next heading. This ensures no rule swallows another's content.

---

### Step 3: Implement split_into_rules() - Build rule dicts
- [x] For each rule, create a dict with:
  - `"rule_id"`: from match.group(1)
  - `"title"`: from match.group(2)
  - `"text"`: the extracted and trimmed text
  - `"full_content"`: f"{rule_id} {title}\n\n{text}"
- [x] Append each dict to the results list
- [x] Return the list

**Why full_content format:** This is what gets embedded and stored in ChromaDB. Starting with the ID and title helps the embeddings understand what each rule is about.

---

### Step 4: Implement search() - Get question vector and query ChromaDB
- [x] Call `embed_question(question)` to convert the question to a vector
- [x] Call `open_collection()` to get the ChromaDB collection
- [x] Query the collection: `collection.query(query_embeddings=[question_vector], n_results=TOP_K)`
- [x] Store the query results (which contain `distances` and `metadatas` lists)

**Why query_embeddings is a list:** ChromaDB's query method accepts a list of vectors (for batch queries), so we wrap our single vector in a list. It returns lists too: `distances[0]` and `metadatas[0]` are for our query.

---

### Step 5: Implement search() - Calculate scores and build passage dicts
- [x] Loop through the results, pairing each distance with its metadata
- [x] For each result, calculate: `score = max(0, min(1, 1 - distance))`
- [x] Build a dict with all metadata fields (`rule_id`, `title`, `text`, `source`) plus the `score`
- [x] Collect all passage dicts in a list
- [x] Return the list (already best-first since ChromaDB returns results sorted by distance)

**Why clamp:** Cosine distance should be in [0, 2] but floating point can give slightly out-of-range values. Clamping ensures scores always stay in [0, 1]. The closer to 1, the more similar the meanings.

---

### Step 6: Implement found_rule_ids() - Extract IDs from reply
- [x] Use `RULE_ID.findall(reply)` to extract all rule ID strings from Gemini's reply
- [x] Build a set of found rule IDs from the passages list: `{p["rule_id"].upper() for p in passages}`
- [x] Convert to uppercase for case-insensitive matching

**Why uppercase comparison:** The student chose case-insensitive matching. Converting everything to uppercase for comparison (while preserving original case in output) is a standard approach.

---

### Step 7: Implement found_rule_ids() - Filter and deduplicate
- [x] Loop through the reply's IDs in order
- [x] For each ID, check if `ID.upper()` is in the found set
- [x] If yes and we haven't seen this ID yet (case-insensitive), add it to the results
- [x] Keep track of seen IDs (uppercase) to prevent duplicates
- [x] Return the filtered list

**Why preserve order:** The docstring says "in the order the reply first names them." This matters for citation display—rules are shown in the order Gemini mentions them, which often reflects importance.

---

## Technical Notes

**Regex pattern:** `RULE_ID_PATTERN` is `r'### \*\*([A-Z]+-\d{3}) (.+?)\*\*'`. The `\*\*` matches literal asterisks (bold markers in markdown). After `clean_markdown()` runs, headings are standardized to this format.

**ChromaDB distance metric:** The collection uses `"hnsw:space": "cosine"`, meaning it returns cosine distances. Cosine distance = 1 - cosine similarity, so we reverse it: score = 1 - distance = cosine similarity.

**Case-insensitive matching:** We'll use `.upper()` for comparisons but preserve the original ID case from the reply when returning results, so "FIN-001" stays "FIN-001" not "fin-001".

**Empty results:** If ChromaDB returns no results (empty collection or no matches), `query()` returns empty lists. Our code will naturally return an empty list of passages.

---

## Verification

After implementing these steps, I will verify:
- All three functions have implementations (no `NotImplementedError`)
- No changes to given functions or files
- No API keys in the code
- All imports already exist (no new imports needed)
