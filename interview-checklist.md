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

1.
2. In `handbook_search.py`, `found_rule_ids()` extracts all rule IDs from Gemini's reply using regex, then filters to keep only those that appear in the passages the search actually returned, preventing hallucinated sources like FIN-099 from being shown as citations. When I asked "What does rule FIN-099 say?", the reply mentioned FIN-099 but `found_rule_ids()` filtered it out because the search never found it, so the response showed no citations—verified in `test_a_made_up_rule_is_never_shown_as_a_source()` and my CLI test which returned `"confidence": {"level": "unsure", "note": "The answer cites no handbook rule."}`.
3. The `get_my_expense_claims` tool in `finnacle_mcp_server/server.py` accepts zero input parameters (enforced by an empty Pydantic model), so the AI model has no way to request another employee's claims. Instead, the tool reads who is asking from `ctx.request_context.meta.asker_id`, which the desk's runtime sets outside the model's control—verified in `test_the_tool_takes_no_inputs()` (the input schema has no properties) and `test_an_employee_sees_only_their_own_claims()` (E017 sees only EXP-0033, never another employee's claims).
4. In `gemini_client.py`, `call_gemini()` retries any exception up to 3 attempts total using tenacity (`stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`, waiting 1s then 2s between attempts). If all 3 attempts fail, it catches `RetryError` and raises `GeminiAPIError`, which `handler.py` catches and turns into a friendly `"I apologize, but I'm having trouble connecting right now..."` reply without exposing internal errors. Verified via `tests/test_module1.py` (`test_a_failure_is_retried`, `test_it_gives_up_after_three_attempts`) and the Wi-Fi-off done check, which returned the apology after 3.3 seconds.
5.
6. In `handbook_search.py`, the system uses **vectors (embeddings) with cosine similarity** to find handbook rules by meaning, not keyword matching—when someone asks "What is my meal limit?", it finds FIN-001 (Meals) even though that rule doesn't contain the word "limit", because the embeddings capture semantic similarity. ChromaDB stores these 768-dimensional vectors and uses **top-k retrieval** (fetching the 5 closest matches) with cosine distance, where `score = max(0, min(1, 1 - distance))` ensures scores stay in [0, 1]. The rule ID filter uses a **set** for O(1) membership checks (`{p["rule_id"].upper() for p in passages}`), so verifying each ID Gemini mentions is instant regardless of how many rules exist—my meal limit question returned score 0.71 for FIN-001 in 1.07 seconds.
7. Each answer reports real token counts from `response.usage_metadata` (`prompt_token_count` -> `input_tokens`, `candidates_token_count` -> `output_tokens`, `total_token_count` -> `total_tokens`) and total elapsed `duration` measured outside the retry loop, while `@traceable` logs usage to LangSmith for cost tracking. On my `What is FinnacleDesk?` check, it used 44 input / 45 output (89 total) tokens in 1.32s.
8.
