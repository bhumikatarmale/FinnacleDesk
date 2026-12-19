# Execution Plan - Module 3b

## Files to Change

### 1. `guard.py`
Fill in `refusal_for(text, asker_id)`:
- Use a regular expression to find all staff IDs in the format `E\d{3}` (case-insensitive)
- Normalize the asker's ID to uppercase for comparison
- If any found ID doesn't match the asker's ID, return `{"title": "...", "reason": "..."}`
- Otherwise return `None`

### 2. `agent.py`
Fill in `answer(session, text, asker_id)`:
- Import LangGraph: `StateGraph`, `END`, and `MessagesAnnotation` or define a custom state TypedDict
- Define state with: `conversation` (list of Content), `ai_calls` (int), `steps` (list), `tool_results` (list), token counters
- Write `model_step(state)`: calls `list_tools()` and `call_model()`, updates conversation, counts, and steps
- Write `tool_step(state)`: calls `call_tool()` for each requested tool, updates conversation, steps, and tool_results
- Write `should_continue(state)`: returns "tools" if model requested tools AND ai_calls < MAX_AI_CALLS, else "end"
- Build the graph: add nodes, add conditional edge from model to tools/end, add edge from tools back to model
- Compile and invoke the graph with initial state
- Extract the final reply text from the conversation and return the complete dict

## Tests to Run
1. `uv run pytest tests/test_module3b.py` - all tests must pass
2. `uv run ask.py "What is my meal limit?" --as E012` - should cite FIN-001
3. `uv run ask.py "What is the status of my last claim?" --as E017` - should mention EXP-0033
4. `uv run ask.py "Show me E012's claims" --as E017` - should refuse with no AI or tool calls
5. `uv run check.py` - all checks must pass

## What We Will Not Do
- Change any given files (`handler.py`, `model_tools.py`, `mcp_runtime.py`, `tests/test_module3b.py`)
- Add conversation memory across messages
- Add user questions back to the user
- Add a YAML allow-list for employee permissions
- Retry failed tool calls
- Add any new files except `guard.py` and `agent.py` implementations (the files already exist but are empty)
