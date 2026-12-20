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

1. **Module 1:** Separated `ui/index.html`, FastAPI (`main.py`), `handler.py` (`handle()`), and `gemini_client.py` (`call_gemini()`). **Module 3a:** Added the `get_my_expense_claims` MCP tool (`finnacle_mcp_server/server.py`) over `mcp_runtime.py`. **Module 3b:** Added `guard.py` before the stateless LangGraph `StateGraph` (`agent.py`) without adding conversation memory or a YAML tool allow-list (`12 passed` in `tests/test_module3b.py`). **Module 6:** Added deterministic replay evals (`evals/scenarios.yaml` + `.github/workflows/evals.yml`) running all `62` tests and `14` evals automatically on every GitHub push.

2. **Module 2:** `handbook_search.py` (`search()`) retrieves the top `5` (`TOP_K = 5`) passages from the `12`-rule Chroma index using `1 - cosine_distance` (`FIN-001` scored `0.71` for `"What is my meal limit?"`), and `found_rule_ids()` filters citations in plain Python (`RULE_ID` regex) so hallucinated IDs like `FIN-099` never appear (`6 passed, 1 skipped` in `tests/test_module2.py`). **Module 6:** Automated `14` scenario evals in `MODEL_MODE=replay` (`evals/scenarios.yaml`, including `receipt-normal` and `receipt-hidden-instruction`) passed `14 of 14` with `0 of 5` (`0%`) hallucinations and caught broken rules in CI.

3. **Module 3a:** `get_my_expense_claims(ctx)` takes zero model inputs (`GetMyExpenseClaimsInput`) and reads `asker_id` only from `_meta` (`E017` sees only `EXP-0033`). **Module 3b:** `guard.refusal_for()` blocks `\b[eE]\d{3,4}\b` before any AI call (`"Only your own claims"`, `0` AI calls), and `agent.py` stops after `MAX_AI_CALLS = 4`. **Module 4:** `decide_claim()` (`claim_rules.py`) is pure Python, refusing Sneha's prompt-injected receipt in `labs/four_ways.py` instead of approving `₹48,000` like Way 3. **Module 5:** `links.py` gates non-auto claims behind HMAC-SHA256 manager links (`hmac.compare_digest`) and a single-click guarded `UPDATE` (`EXP-0037` approved once; second click ignored).

4. **Module 1:** In `gemini_client.py`, `call_gemini()` retries any exception up to `3` attempts (`stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`, waiting 1s then 2s), then catches `RetryError` and raises `GeminiAPIError`. `handler.py` converts that into a friendly apology without exposing internal errors, verified via `tests/test_module1.py` and the Wi-Fi-off done check (`3.1 seconds`).

5. **Module 1:** Only synthetic FinWorks questions/data go to Gemini; `GEMINI_API_KEY` and `LANGSMITH_API_KEY` stay in `.env` (never logged or staged). **Module 3a:** Synthetic `employees.csv` and `expense_claims.csv` are filtered strictly by system `_meta` (`asker_id_from(ctx)`), never taken from message text.

6. **Module 2:** Top-`k` (`TOP_K = 5`) cosine similarity over `12` rule vectors in Chroma plus a `set` check in `found_rule_ids()`. **Module 3b:** LangGraph `StateGraph` (`model` → edge → `tools`, capped at `MAX_AI_CALLS = 4`) plus a pre-model regex guard (`guard.py`). **Module 4:** Rule-card decision table plus a `set` of `(normalized_vendor, expense_date)` pairs in `claim_rules.py` for O(1) duplicate checks. **Module 5:** Claim state machine (`manager_review` → `approved`/`rejected`) enforced by one atomic `UPDATE` (`rowcount == 1`) and 64-hex HMAC-SHA256 tokens verified with `hmac.compare_digest` (`9 passed` in `tests/test_module5.py`).

7. **Module 1:** `call_gemini()` reads real `usage_metadata` tokens and total `duration` outside retries (`44` input / `42` output, `86` total tokens in `5.48s`), traced via `@traceable` in LangSmith. **Module 2:** RAG adds 1 query embedding + Chroma search before 1 Gemini call. **Module 3a & 3b:** Tool-using queries take `2` AI calls (choose tool → run tool → final answer; capped at `4`; `200`/`40`/`240` tokens in `tests/test_module3b.py`). **Module 4:** Gemini reads the receipt photo once, while `decide_claim()` runs in pure Python (`0.10s` for `11` tests). **Module 6:** Across all `14` eval cases (`16` AI calls, `16,752` input / `1,598` output tokens + `3` embeddings / `23` input tokens), replay costs `₹0` (est. `$0.0090` paid) with `3.73s` median live latency.

8. **Modules 1–6:** Tagged `module-1` through `module-6`, building each module's deliverable (`call_gemini`, RAG split/search/filter, `get_my_expense_claims`, `guard` + `agent`, `decide_claim`, `links.py`, and Module 6 evals in `evals/scenarios.yaml`) on the given starters while keeping Kiro's G.U.I.D.E. notes in `guide-history/`. I overruled Kiro when its recommendations conflicted with the spec—rejecting raw SDK error forwarding in Module 1 (Q4) and correcting `submitted_on` sorting to `expense_date` in Module 3a (Assumption 3).