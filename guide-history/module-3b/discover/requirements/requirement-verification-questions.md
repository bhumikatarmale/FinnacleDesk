# Requirement Verification Questions - Module 3b

## Q1: Staff ID format detection
When checking for staff IDs in the guard, should it match:
- A) Only the exact format `E` followed by 3 digits (E012, e012)
- B) `E` followed by 2 or more digits (E12, E012, E0123)
- C) `E` followed by exactly 3 digits, and also catch common variations like spaces (E 012)
- D) Other (please describe)

**Recommended: A** - The context and test examples show E012 and e012, suggesting exactly 3 digits.

[Answer]: A

## Q2: What if the message contains multiple staff IDs?
If a message says "Compare E012's claims to E017's claims":
- A) Refuse if any staff ID besides the asker's appears (refuse for E017 asking about E012)
- B) Allow if the asker's ID is among them (allow for E017 asking about E012 and E017)
- C) Count how many unique IDs appear and refuse only if more than one besides the asker's
- D) Other (please describe)

**Recommended: A** - The guardrail is "a question about another employee's claims is refused", so any other employee's ID triggers the refusal.

[Answer]: A

## Q3: Agent loop control
The agent must stop after 4 AI calls. When this limit is hit:
- A) Return whatever reply text the model gave so far (which might be empty "")
- B) Return a generated message like "I ran out of thinking steps"
- C) Return empty string "" for the reply, with the steps showing what happened
- D) Other (please describe)

**Recommended: A** - The success criteria and tests suggest returning what the model gave (the test checks `result["ai_calls"] <= 4` and that the reply might be ""), and the instructions say return "" if stopped at the limit without a final answer.

[Answer]: A

## Q4: Tool call error handling
If a tool call fails (for example the MCP server returns an error):
- A) Stop the agent and return an error message to the user
- B) Pass the error back to the model in the tool result, let it decide what to do next
- C) Retry the tool call once, then pass the error to the model
- D) Other (please describe)

**Recommended: B** - The given `model_tools.py` has `tool_step()` that handles both success and error, and `tool_reply()` accepts exceptions. This suggests errors go back to the model as tool results.

[Answer]: B

## Q5: Conversation state between turns
This module builds an agent for one message. Should it:
- A) Keep no memory between messages (each message starts fresh with just the user's text)
- B) Accept a conversation history parameter and maintain context across messages
- C) Store conversation history in a database or file
- D) Other (please describe)

**Recommended: A** - The rules say "Conversation memory... [is] in the full build that your facilitator shows; [it is] not part of this module." Each call to `agent.answer()` gets just `text` and `asker_id`.

[Answer]: A

## Q6: LangGraph state structure
The LangGraph state should track:
- A) Only the conversation (list of Content objects) and let each step add to its own lists
- B) Conversation, plus ai_calls counter, plus steps list, plus tool_results list, all updated in the nodes
- C) Everything returned in the final dict (reply, steps, ai_calls, tokens, tool_results) 
- D) Other (please describe)

**Recommended: B** - The state needs the conversation for the model, counters for the routing decision (ai_calls < 4?), and lists to collect steps and tool_results. The reply and token totals can be computed at the end.

[Answer]: B

---

## Assumptions
1. The MCP server is already running and has `search_handbook` and `get_my_expense_claims` tools.
2. The staff ID check is case-insensitive (E012 or e012 both match).
3. The routing edge checks both "did the model ask for tools?" and "have we made fewer than 4 AI calls?" to decide whether to continue.
4. Tool results are collected with their names so `handler.py` can find `search_handbook` results for citations.
5. The model's thinking (Gemini 3's thought signatures) is kept in the Content objects but not shown in the reply text.
