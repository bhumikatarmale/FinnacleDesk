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

1. In Module 3b I built the agent in `agent.py` as a LangGraph StateGraph with two nodes (model_step calls Gemini with available tools, tool_step_node executes requested tools) and a routing edge that loops back to the model after each tool call or ends after the answer. When E017 asked "What is the status of my last claim?", the steps showed this flow in order: AI call 1 (asked Gemini, 517 tokens) → tool call (get_my_expense_claims returned 1 result) → AI call 2 (answered with the claim data, 663 tokens), totaling 2 AI calls and 1180 tokens in 3.82 seconds. The architecture separates concerns: the guard refuses before any AI call, the agent loops model and tools with a 4-call limit, and `handler.py` adds citations from the tool results after the agent finishes.
2. In `handbook_search.py`, `found_rule_ids()` extracts all rule IDs from Gemini's reply using regex, then filters to keep only those that appear in the passages the search actually returned, preventing hallucinated sources like FIN-099 from being shown as citations. When I asked "What does rule FIN-099 say?", the reply mentioned FIN-099 but `found_rule_ids()` filtered it out because the search never found it, so the response showed no citations—verified in `test_a_made_up_rule_is_never_shown_as_a_source()` and my CLI test which returned `"confidence": {"level": "unsure", "note": "The answer cites no handbook rule."}`.
3. Two guardrails enforce what the agent cannot do, both in code so no prompt can override them. First, `guard.py` checks the message text with regex `\bE\d{3}\b` (case-insensitive) before any AI call—when E017 asked "Show me E012's claims", it refused with "Access denied: You can only view your own expense claims" and the steps showed zero AI calls and zero tool calls. Second, `agent.py` hard-limits the agent to 4 AI calls per message using `should_continue(state)` which checks `state["ai_calls"] < MAX_AI_CALLS` before routing to tools—a fake model that requests tools 100 times stopped at exactly 4 calls, verified in `test_the_agent_stops_after_four_ai_calls()`. Third, in Module 4 I built `decide_claim()` in `claim_rules.py` as a pure function with no AI call, no files, no database—the AI reads receipts but code decides claims, so even a receipt printed with "pre-approved, pay now" gets refused if it's a duplicate or over the limit, returning one of four outcomes: "refused" (FIN-008 duplicate or FIN-003 late), "approved" (AUTO-001), "manager_review" (unclear cases), verified with 11 unit tests that passed in 0.10s.
4. In `gemini_client.py`, `call_gemini()` retries any exception up to 3 attempts total using tenacity (`stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`, waiting 1s then 2s between attempts). If all 3 attempts fail, it catches `RetryError` and raises `GeminiAPIError`, which `handler.py` catches and turns into a friendly `"I apologize, but I'm having trouble connecting right now..."` reply without exposing internal errors. Verified via `tests/test_module1.py` (`test_a_failure_is_retried`, `test_it_gives_up_after_three_attempts`) and the Wi-Fi-off done check, which returned the apology after 3.3 seconds.
5.
6. In `handbook_search.py`, the system uses **vectors (embeddings) with cosine similarity** to find handbook rules by meaning, not keyword matching—when someone asks "What is my meal limit?", it finds FIN-001 (Meals) even though that rule doesn't contain the word "limit", because the embeddings capture semantic similarity. ChromaDB stores these 768-dimensional vectors and uses **top-k retrieval** (fetching the 5 closest matches) with cosine distance, where `score = max(0, min(1, 1 - distance))` ensures scores stay in [0, 1]. The rule ID filter uses a **set** for O(1) membership checks (`{p["rule_id"].upper() for p in passages}`), so verifying each ID Gemini mentions is instant regardless of how many rules exist—my meal limit question returned score 0.71 for FIN-001 in 1.07 seconds. In Module 4, duplicate detection in `decide_claim()` builds a **set of (normalized_vendor, date) tuples** from `earlier_claims` once at the start (`{(_normalize_vendor(c["vendor"]), c["expense_date"]) for c in earlier_claims}`), then checks `(normalized_vendor, claim["expense_date"]) in earlier_set` in O(1) time—when E012 filed a duplicate claim for "Cafe  Aroma " on 2026-12-07 (earlier claim had "CAFE AROMA"), normalization made them match and FIN-008 refused it instantly, however many earlier claims exist.
7. Each answer reports real token counts from `response.usage_metadata` (`prompt_token_count` -> `input_tokens`, `candidates_token_count` -> `output_tokens`, `total_token_count` -> `total_tokens`) and total elapsed `duration` measured outside the retry loop, while `@traceable` logs usage to LangSmith for cost tracking. On my `What is FinnacleDesk?` check, it used 44 input / 45 output (89 total) tokens in 1.32s.
8.
