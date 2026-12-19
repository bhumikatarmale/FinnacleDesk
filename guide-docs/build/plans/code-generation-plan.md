# Code Generation Plan - Module 3b

## guard.py

- [x] Import `re` for regular expressions
- [x] Define the staff ID pattern: `r'\bE\d{3}\b'` with case-insensitive flag
- [x] In `refusal_for()`:
  - [x] Find all staff IDs in the text using `re.findall()` with `re.IGNORECASE`
  - [x] Normalize found IDs to uppercase
  - [x] Normalize asker_id to uppercase
  - [x] Check if any found ID differs from asker_id
  - [x] If yes, return `{"title": "Access denied", "reason": "You can only view your own expense claims."}`
  - [x] If no, return `None`

## agent.py

- [x] Import from LangGraph: `StateGraph`, `END`
- [x] Import `TypedDict`, `Annotated` from `typing`
- [x] Import `operator` for the `add` reducer
- [x] Import `types` from `google.genai`
- [x] Import from `model_tools`: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`

- [x] Define `AgentState` TypedDict with:
  - [x] `conversation`: list of Content objects
  - [x] `ai_calls`: int counter
  - [x] `steps`: list with `add` reducer
  - [x] `tool_results`: list with `add` reducer
  - [x] `input_tokens`: int counter
  - [x] `output_tokens`: int counter
  - [x] `total_tokens`: int counter
  - [x] `session`: ClientSession
  - [x] `asker_id`: str

- [x] Define `model_step(state: AgentState) -> dict`:
  - [x] Get available tools from `await list_tools(state["session"])`
  - [x] Call the model with `await call_model(state["conversation"], tools)`
  - [x] Append the model's Content to conversation
  - [x] Create AI step dict using `ai_step(state["ai_calls"] + 1, result)`
  - [x] Return updates: ai_calls +1, steps (new list with the ai_step), tokens added

- [x] Define `tool_step(state: AgentState) -> dict`:
  - [x] Get the last Content from conversation (the model's reply with tool calls)
  - [x] Extract tool_calls from the Content's parts
  - [x] For each tool call:
    - [x] Call `await call_tool(state["session"], call.name, call.args, state["asker_id"])`
    - [x] Catch exceptions and store as error
    - [x] Record the tool name and data/error
    - [x] Create tool step dict using `tool_step()`
  - [x] Create tool reply Content using `tool_reply(calls_and_results)`
  - [x] Append tool reply to conversation
  - [x] Return updates: steps (list of tool steps), tool_results (list of tool data)

- [x] Define `should_continue(state: AgentState) -> str`:
  - [x] Get the last Content from conversation
  - [x] Check if it has tool calls in its parts
  - [x] If yes and `state["ai_calls"] < MAX_AI_CALLS`, return "tools"
  - [x] Otherwise return "end"

- [x] In `answer()`:
  - [x] Create initial Content with the user's text
  - [x] Initialize state dict with all fields
  - [x] Create StateGraph with AgentState
  - [x] Add "model" node with model_step
  - [x] Add "tools" node with tool_step
  - [x] Set "model" as entry point
  - [x] Add conditional edge: model -> should_continue -> {"tools": "tools", "end": END}
  - [x] Add edge: tools -> model
  - [x] Compile the graph
  - [x] Invoke with initial state
  - [x] Extract final reply text from the last model Content in conversation
  - [x] Return dict with reply, steps, ai_calls, tokens, tool_results
