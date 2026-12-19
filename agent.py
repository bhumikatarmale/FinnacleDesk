"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import operator
import time
from typing import Annotated, TypedDict

from google.genai import types
from langgraph.graph import END, StateGraph
from mcp import ClientSession

from model_tools import ai_step, call_model, call_tool, list_tools, tool_reply, tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class AgentState(TypedDict):
    """State tracked through the agent's execution."""
    conversation: list[types.Content]
    ai_calls: int
    steps: Annotated[list[dict], operator.add]
    tool_results: Annotated[list[dict], operator.add]
    input_tokens: int
    output_tokens: int
    total_tokens: int
    session: ClientSession
    asker_id: str


async def model_step(state: AgentState) -> dict:
    """Call the AI model with the conversation and available tools."""
    # Get available tools from MCP server
    tools = await list_tools(state["session"])
    
    # Call the model
    result = await call_model(state["conversation"], tools)
    
    # Append the model's reply to conversation
    conversation = state["conversation"] + [result["content"]]
    
    # Create the AI step for display
    ai_calls = state["ai_calls"] + 1
    step = ai_step(ai_calls, result)
    
    # Update token counts
    usage = result["usage_metadata"]
    
    return {
        "conversation": conversation,
        "ai_calls": ai_calls,
        "steps": [step],
        "input_tokens": state["input_tokens"] + usage["input_tokens"],
        "output_tokens": state["output_tokens"] + usage["output_tokens"],
        "total_tokens": state["total_tokens"] + usage["total_tokens"],
    }


async def tool_step_node(state: AgentState) -> dict:
    """Call each tool the model requested."""
    # Get the model's last reply (which has the tool calls)
    last_content = state["conversation"][-1]
    
    # Extract tool calls from the content's parts
    tool_calls = [part.function_call for part in last_content.parts if part.function_call]
    
    # Call each tool and collect results
    calls_and_results = []
    steps = []
    tool_results = []
    
    for call in tool_calls:
        start = time.time()
        try:
            result = await call_tool(state["session"], call.name, call.args, state["asker_id"])
            calls_and_results.append((call, result))
            tool_results.append({"name": call.name, "data": result})
            step = tool_step(call.name, result, time.time() - start)
        except Exception as e:
            calls_and_results.append((call, e))
            step = tool_step(call.name, e, time.time() - start)
        steps.append(step)
    
    # Create the tool reply message for the model
    tool_reply_content = tool_reply(calls_and_results)
    conversation = state["conversation"] + [tool_reply_content]
    
    return {
        "conversation": conversation,
        "steps": steps,
        "tool_results": tool_results,
    }


def should_continue(state: AgentState) -> str:
    """Decide whether to call tools or end."""
    # Check if the last message has tool calls
    last_content = state["conversation"][-1]
    has_tool_calls = any(part.function_call for part in last_content.parts)
    
    # Continue to tools if the model requested them and we haven't hit the limit
    if has_tool_calls and state["ai_calls"] < MAX_AI_CALLS:
        return "tools"
    else:
        return "end"


async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    """Answer one message with a LangGraph StateGraph: a model step, a tool step, and a routing edge.

    Start the conversation with the employee's message:
        [types.Content(role="user", parts=[types.Part(text=text)])]
    After the model step, the edge goes to the tool step if the model asked for tools (and fewer
    than MAX_AI_CALLS calls have been made), otherwise it ends. After the tool step, go back to the
    model. Change state only inside the steps; LangGraph ignores state changed in an edge.

    Return a dict with:
    - reply: the model's final text ("" if it stopped at the limit without one);
    - steps: the "What I did" lines in the order they happened (use ai_step() and tool_step());
    - ai_calls, input_tokens, output_tokens, total_tokens: summed over the AI calls;
    - tool_results: a list of {"name": tool name, "data": what the tool returned}.
    """
    # Create initial conversation with the user's message
    initial_content = types.Content(role="user", parts=[types.Part(text=text)])
    
    # Initialize state
    initial_state: AgentState = {
        "conversation": [initial_content],
        "ai_calls": 0,
        "steps": [],
        "tool_results": [],
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "session": session,
        "asker_id": asker_id,
    }
    
    # Build the graph
    graph = StateGraph(AgentState)
    
    # Add nodes
    graph.add_node("model", model_step)
    graph.add_node("tools", tool_step_node)
    
    # Set entry point
    graph.set_entry_point("model")
    
    # Add edges
    graph.add_conditional_edges(
        "model",
        should_continue,
        {
            "tools": "tools",
            "end": END,
        }
    )
    graph.add_edge("tools", "model")
    
    # Compile and run
    app = graph.compile()
    final_state = await app.ainvoke(initial_state)
    
    # Extract the final reply text from the last model Content
    reply = ""
    for content in reversed(final_state["conversation"]):
        if content.role == "model":
            # Get text from parts, excluding thoughts
            reply = "".join(
                part.text for part in content.parts 
                if part.text and not getattr(part, "thought", None)
            ).strip()
            break
    
    return {
        "reply": reply,
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
