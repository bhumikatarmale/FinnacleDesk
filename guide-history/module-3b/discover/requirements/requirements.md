# Requirements - Module 3b: Guard and Agent

## Goal
Add an AI agent that uses tools to answer employee questions about Finance policies and their own expense claims. The agent loops: the model decides which tool to call, the desk calls it, the model uses the result to answer. Two code-enforced guardrails protect against misuse and cost overruns.

## Functional Requirements

### FR1: Guard refuses questions about other employees
Before any AI call, `guard.refusal_for(text, asker_id)` checks the message text for staff IDs in the format E### (case-insensitive). If the message contains any staff ID other than the asker's own ID, it returns a refusal dict with a `title` and a `reason` explaining why. Otherwise it returns `None` and the message continues to the agent.

**Test:** Send "Show me E012's claims" as employee E017. The response includes a refusal, and the steps show no AI call and no tool call.

### FR2: Agent loops up to 4 AI calls
`agent.answer(session, text, asker_id)` is a LangGraph StateGraph with two nodes and one routing edge:
- **Model node:** calls the AI model with the conversation and available tools; appends the model's reply to the conversation; records the AI step, updates token counts and ai_calls counter.
- **Tool node:** calls each tool the model requested; appends the tool results to the conversation; records each tool step with name and data.
- **Routing edge:** after the model node, routes to the tool node if the model asked for tools AND fewer than 4 AI calls have been made; otherwise ends. After the tool node, always routes back to the model node.

The agent returns the model's final reply text (or empty string "" if stopped at the limit), the steps in order, the ai_calls count, token totals, and tool_results list.

**Test:** Run the test suite, which uses a fake model that requests the claims tool then answers. The result has 2 AI calls, the claims data, and steps in order: ai, tool, ai. A fake model that never stops asking for tools makes at most 4 AI calls.

### FR3: Steps appear in the order they happened
The returned `steps` list contains one entry for each AI call and each tool call, in chronological order. Each step has a `kind` (ai, tool, search, or refusal) and a `title` describing what happened.

**Test:** The test suite checks that `[s["kind"] for s in result["steps"]]` equals `["ai", "tool", "ai"]` for a one-tool-call conversation.

### FR4: Real tool results are collected
The `tool_results` list contains one dict per tool call, with the tool's `name` and the `data` it returned. This lets `handler.py` find handbook search results for citation extraction.

**Test:** Ask "What is the status of my last claim?" as E017. The tool_results includes `get_my_expense_claims` with EXP-0033 in the data, and the reply mentions that claim ID.

## Guardrails

### GR1: No AI call for refused messages (code-enforced)
`handler.py` calls `guard.refusal_for()` before `agent.answer()`. A refused message never reaches the AI model, so nothing about another employee's claims can leak into the model's context or logs.

**How enforced:** The guard runs first in `handler.py`. If it returns a refusal dict, `handle()` returns immediately with a refusal response and never calls `run_with_mcp()` or the agent.

**Test:** The test suite uses a fake model that counts its calls. For "Show me E012's claims" as E017, `model.calls == 0` after `handler.handle()` returns.

### GR2: Maximum 4 AI calls per message (code-enforced)
A confused or malicious model that keeps requesting tools will not loop forever and run up API costs. The agent hard-stops after 4 AI calls.

**How enforced:** The state tracks `ai_calls`. The routing edge after the model node checks `ai_calls < MAX_AI_CALLS` (which is 4). If the limit is reached, the edge routes to END even if the model requested tools.

**Test:** A fake model that asks for tools 100 times in a row makes at most 4 calls. The returned `ai_calls` is 4 or less.

## Out of Scope
- Conversation memory across messages (the full build has this)
- Asking the user clarifying questions mid-conversation
- An allow-list of which employees may ask which questions (YAML config in the full build)
- Retrying failed tool calls
