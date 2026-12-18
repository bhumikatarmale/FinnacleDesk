# Requirements Verification Questions - Module 2

## Question 1: Rule Text Boundaries
When splitting the handbook, where does a rule's text end?

A. At the next rule heading (starting with ###) (recommended)  
B. At any heading (## or ###)  
C. At two blank lines  
D. Other (please describe)

**Recommended:** A  
**Why:** The docstring says "A rule's text runs from the end of its heading to the start of the next heading." Looking at the handbook, rules use ### headings (like "### **FIN-001 Meals**"), so each rule's text should stop when the next ### heading begins.

[Answer]:A

---

## Question 2: Score Clamping
When converting Chroma's cosine distance to a score, should negative scores be clamped to 0?

A. Yes, clamp scores to [0, 1] range (recommended)  
B. No, allow negative scores  
C. Other (please describe)

**Recommended:** A  
**Why:** The rules say "score from 0 to 1" and "1 minus the cosine distance that Chroma returns, kept between 0 and 1". Cosine distance can theoretically be slightly negative or above 2 due to floating point, so we should clamp to ensure scores stay in [0, 1].

[Answer]:A

---

## Question 3: Rule ID Matching in Reply
When finding rule IDs in the reply text, should we match case-insensitively?

A. No, match exactly as written (FIN-001 only matches FIN-001) (recommended)  
B. Yes, match case-insensitively (fin-001 would match FIN-001)  
C. Other (please describe)

**Recommended:** A  
**Why:** The RULE_ID pattern is `[A-Z]+-\d{3}` (capital letters only), and the handbook uses all-caps IDs. Gemini is prompted to cite rule IDs in the standard format, so exact matching is cleaner and avoids false positives.

[Answer]:B

---

## Question 4: Duplicate Rule IDs in Reply
If the reply mentions the same rule ID multiple times, should it appear once or multiple times in the returned list?

A. Once only (deduplicated, in order of first mention) (recommended)  
B. Multiple times (once per mention)  
C. Other (please describe)

**Recommended:** A  
**Why:** The docstring says "in the order the reply first names them"—the word "first" suggests each ID appears once. Citations in the UI would show each rule once, and deduplication is standard for citation lists.

[Answer]:A

---

## Question 5: Empty Search Results
What should `search()` return if Chroma returns no results (empty collection or no matches)?

A. An empty list [] (recommended)  
B. Raise an exception  
C. Return a default passage  
D. Other (please describe)

**Recommended:** A  
**Why:** The handler checks `if passages:` to decide whether to use handbook context, so returning an empty list lets the system fall back gracefully to the non-RAG path.

[Answer]:A

---

## Question 6: Rule Heading Format Variations
If the handbook has headings in different formats (with or without bold markers), how should split_into_rules handle them?

A. Use only the RULE_ID_PATTERN as given, which matches `### **FIN-001 Title**` (recommended)  
B. Try to handle multiple formats  
C. Other (please describe)

**Recommended:** A  
**Why:** The prompt says "uses the given `RULE_ID_PATTERN`" and the pattern is specifically `### \*\*([A-Z]+-\d{3}) (.+?)\*\*`. The clean_markdown() function standardizes the format before split_into_rules() runs, so we should trust that preprocessing.

[Answer]:A

---

## Assumptions

1. **Full content format:** The `full_content` field should be `"{rule_id} {title}\n\n{text}"` as specified in the docstring—this is what gets embedded and what appears in search results.

2. **Whitespace trimming:** Each rule's text should have leading/trailing whitespace stripped, so we don't embed or return unnecessary blank lines.

3. **Chroma query format:** The collection's `query()` method is called with `query_embeddings=[vector]` (a list containing one vector) and `n_results=TOP_K`, returning a dict with `distances` and `metadatas` lists.

4. **Distance vs similarity:** Chroma's cosine metric returns distances (0 = identical, 2 = opposite), so score = 1 - distance gives us similarity (1 = identical, 0 = opposite, negative = less than opposite which we clamp to 0).

5. **Rule ID extraction order:** We'll scan the reply left-to-right for rule IDs, keeping them in the order they first appear.

6. **Passage fields:** The search() function should return all metadata fields from Chroma (rule_id, title, text, source) plus the calculated score.
