"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import StateGraph, END
from mcp import ClientSession

from model_tools import list_tools, call_model, call_tool, tool_reply, ai_step, tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class AgentState(TypedDict):
    """State for the agent graph."""
    conversation: list[types.Content]
    tools: list[dict]
    asker_id: str
    reply: str
    steps: list[dict]
    ai_calls: int
    input_tokens: int
    output_tokens: int
    total_tokens: int
    tool_results: list[dict]


async def model_node(state: AgentState) -> dict:
    """Call Gemini with the current conversation and tools."""
    result = await call_model(state["conversation"], state["tools"])
    
    # Increment AI call counter
    ai_calls = state["ai_calls"] + 1
    
    # Update token counters
    usage = result["usage_metadata"]
    input_tokens = state["input_tokens"] + usage["input_tokens"]
    output_tokens = state["output_tokens"] + usage["output_tokens"]
    total_tokens = state["total_tokens"] + usage["total_tokens"]
    
    # Append the model's Content to conversation
    conversation = state["conversation"] + [result["content"]]
    
    # Append the AI step
    steps = state["steps"] + [ai_step(ai_calls, result)]
    
    # Store the reply text
    reply = result["text"]
    
    return {
        "conversation": conversation,
        "ai_calls": ai_calls,
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "total_tokens": total_tokens,
        "steps": steps,
        "reply": reply,
    }


async def tool_node(state: AgentState, session: ClientSession) -> dict:
    """Call each requested tool and build the tool reply message."""
    # Get the last message's tool calls
    last_message = state["conversation"][-1]
    tool_calls = [part.function_call for part in last_message.parts if part.function_call]
    
    # Call each tool and record results
    calls_and_results = []
    tool_results = list(state["tool_results"])  # Copy existing results
    steps = list(state["steps"])  # Copy existing steps
    
    for call in tool_calls:
        start = time.time()
        try:
            result = await call_tool(session, call.name, call.args, state["asker_id"])
            calls_and_results.append((call, result))
            tool_results.append({"name": call.name, "data": result})
            steps.append(tool_step(call.name, result, time.time() - start))
        except Exception as e:
            calls_and_results.append((call, e))
            tool_results.append({"name": call.name, "data": None})
            steps.append(tool_step(call.name, e, time.time() - start))
    
    # Build the tool reply message for Gemini
    tool_reply_content = tool_reply(calls_and_results)
    conversation = state["conversation"] + [tool_reply_content]
    
    return {
        "conversation": conversation,
        "tool_results": tool_results,
        "steps": steps,
    }


def should_continue(state: AgentState) -> str:
    """Route to tools if the model requested them and we haven't hit the limit, else END."""
    last_message = state["conversation"][-1]
    has_tool_calls = any(part.function_call for part in last_message.parts)
    
    if has_tool_calls and state["ai_calls"] < MAX_AI_CALLS:
        return "tools"
    else:
        return END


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
    # Fetch available tools
    tools = await list_tools(session)
    
    # Create initial state
    initial_state: AgentState = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "tools": tools,
        "asker_id": asker_id,
        "reply": "",
        "steps": [],
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "tool_results": [],
    }
    
    # Build the graph
    graph = StateGraph(AgentState)
    
    # Add nodes - wrap tool_node to capture session
    graph.add_node("model", model_node)
    
    # Create an async wrapper for tool_node that captures session
    async def tools_with_session(state: AgentState) -> dict:
        return await tool_node(state, session)
    
    graph.add_node("tools", tools_with_session)
    
    # Set entry point
    graph.set_entry_point("model")
    
    # Add conditional edge from model
    graph.add_conditional_edges("model", should_continue)
    
    # Add edge from tools back to model
    graph.add_edge("tools", "model")
    
    # Compile and invoke
    app = graph.compile()
    final_state = await app.ainvoke(initial_state)
    
    # Return the required fields
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
