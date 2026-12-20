# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.
1. **Module 1:** I split up `ui/index.html`, FastAPI (`main.py`), `handler.py` (`handle()`) and `gemini_client.py` (`call_gemini()`). **Module 3a:** I built the `get_my_expense_claims` MCP tool (`finnacle_mcp_server/server.py`) on top of `mcp_runtime.py`. **Module 3b:** I put `guard.py` in front of the stateless LangGraph `StateGraph` (`agent.py`). I did not add conversation memory or a YAML tool allow‑list. The tests show `12 passed` in `tests/test_module3b.py`. **Module 6:** I set up replay evals that always give the result (`evals/scenarios.yaml` plus `.github/workflows/evals.yml`). They run all `62` tests and `14` evals every time someone pushes to GitHub.

2. **Module 2:** `handbook_search.py` (`search()`) pulls the 5 (`TOP_K = 5`) passages from the `12`‑rule Chroma index using `1. Cosine_distance`. For example, `FIN‑001` scored `0.71` for the question `"What is my meal limit?"`. The function `found_rule_ids()` filters citations in Python with a `RULE_ID` regex. That way fake IDs like `FIN‑099` never show up. The test results show `6 passed, 1 skipped` in `tests/test_module2.py`. **Module 6:** I set `14` scenario evals to run on their own in `MODEL_MODE=replay` (`evals/scenarios.yaml`, which includes `and `receipt‑hidden‑instruction`). All `14 of 14` evals passed with `0 of 5` hallucinations (`0%`). The CI caught any broken rules.

3. **Module 3a:** The function `get_my_expense_claims(ctx)` takes no model inputs (`GetMyExpenseClaimsInput`). It reads the `asker_id` from the `_field. So `E017` sees EXP‑0033`. **Module 3b:** The function `guard.refusal_for()` blocks any pattern matching `\b[eE]\d{3,4}\b` before any AI call is made. It returns the message `" your claims"`. Makes `0` AI calls. The script `agent.py` stops after `MAX_AI_CALLS = 4`. **Module 4:** The function `decide_claim()` in `claim_rules.py` is Python. It refuses Snehas prompt‑injected receipt in `labs/four_ways.py`, so it does not approve `₹48,000` the way Way 3 did. **Module 5:** In `links.py`, non‑auto claims sit behind. Manager links that use `hmac.compare_digest`. The single‑click guarded `UPDATE` lets `EXP‑0037` be approved once. A second click is ignored.

4. **Module 1:** Inside `gemini_client.py`, the function `call_gemini()` retries any exception up to three times. It uses `stop_after_attempt(3)`. Wait_exponential(multiplier=1, min=1, max=4)`. It waits 1 second 2 seconds. After the retries fail, it catches `RetryError`. Then it raises a `GeminiAPIError`. The file `handler.py` turns that error into an apology. Does not show errors. The tests in `tests/test_module1.py` confirm this. The Wi‑Fi‑off check takes 3.1 seconds.

5. **Module 1:** I send made‑up FinWorks questions and data to Gemini. The keys `GEMINI_API_KEY`, `LANGSMITH_API_KEY` stay in the `.env` file. They are never committed. **Module 3a:** The made‑up files `employees.csv` and `expense_claims.csv` are filtered strictly by the system `_field using `asker_id_from(ctx)`. They are never taken from the message text.

6. **Module 2:** The system uses top‑k (`TOP_K = 5`) cosine similarity over twelve rule vectors in Chroma. It also uses a `set` check inside `found_rule_ids()`. **Module 3b:** The LangGraph `StateGraph` links `model` to `tools` with an edge. It caps the number of AI calls at `MAX_AI_CALLS = 4`. It also runs a pre‑model regex guard defined in `guard.py`. **Module 4:** The decision table in `claim_rules.py` holds a `set` of `(normalized_vendor, expense_date)` pairs for O(1) checks. **Module 5:** The claim state machine moves from `manager_review` to either `approved` or `rejected`. An atomic `UPDATE` enforces this, where `rowcount == 1`. It uses 64‑hex HMAC‑SHA256 tokens checked with `hmac.compare_digest`. The tests show nine passes in `tests/test_module5.py`.

7. **Module 1:** `call_gemini()` reads usage_metadata` tokens and total `duration` outside retries (`44` input / `42` output, `86` tokens in `5.48s`), traced via `@traceable` in LangSmith.

**Module 2:** RAG adds 1 query embedding plus a Chroma search before 1 Gemini call.

**Module. 3B:** Queries that use a tool take `2` AI calls (pick the tool, run it, answer; capped at `4`; `200`/`40`/`240` tokens in `tests/test_module3b.py`).

**Module 4:** Gemini reads the receipt photo once, while `decide_claim()` runs in Python (`0.10s` for `11` tests).

**Module 6:** Across all `14` eval cases (`16` AI calls, `16,752` input / `1,598` output tokens plus `3` embeddings / `23` input tokens), replay costs `₹0` (est. `$0.0090` Paid) with `3.73s` latency.

8. **Modules 1–6:** Tagged `module-1` through `module-6`, building each modules `call_gemini`, RAG split/search/filter, `get_my_expense_claims`, `guard` + `agent`, `decide_claim`, `links.py` and Module 6 evals in `evals/scenarios.yaml`) on the given starters while keeping Kiros G.U.I.D.E. Notes in `guide-history/`. I went against Kiro when its advice clashed with the spec. I rejected raw SDK error forwarding in Module 1 (Q4) and fixed `submitted_on` sorting to `expense_date` in Module 3a (Assumption 3).