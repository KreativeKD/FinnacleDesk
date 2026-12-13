# Execution Plan - Module 3b: The Guard and the Agent

## Files to Change

### 1. guard.py
**Current state:** Empty function `refusal_for(text, asker_id)` with a NotImplementedError.

**Changes:**
- Import `re` for regular expression matching
- Find all staff IDs in the text using `re.findall(r'\bE\d+\b', text, re.IGNORECASE)`
- Compare each found ID (uppercased) against the asker's ID (uppercased) for case-insensitive matching
- If any ID differs from the asker's, return `{"title": "Privacy restriction", "reason": "For privacy reasons, you can only view your own expense claims. Please contact Finance if you need information about other employees."}`
- Otherwise return `None`

**Why this order:** The guard must work first because the handler calls it before the agent. It's also simpler than the agent (10 lines vs ~80), so it's a good warm-up.

### 2. agent.py
**Current state:** Empty function `answer(session, text, asker_id)` with a NotImplementedError and MAX_AI_CALLS constant.

**Changes:**
- Import LangGraph: `from langgraph.graph import StateGraph, END`
- Import typing: `from typing import TypedDict`
- Import the given helpers: `from model_tools import list_tools, call_model, call_tool, tool_reply, ai_step, tool_step`
- Import Gemini types: `from google.genai import types`
- Import time for measuring tool call duration
- Define the state TypedDict with 10 fields: conversation, tools, asker_id, reply, steps, ai_calls, input_tokens, output_tokens, total_tokens, tool_results
- Write the model node: async function that calls Gemini, updates counters and conversation, appends ai_step
- Write the tool node: async function that calls each requested tool (catching errors), records results, appends tool_steps, adds tool_reply to conversation
- Write the routing function: checks if model requested tools AND ai_calls < MAX_AI_CALLS
- Build the graph: add both nodes, add conditional edge from model, add edge from tools back to model
- Compile and invoke the graph with initial state
- Return the final state as a dict with the required fields

**Why this order:** The agent depends on the guard being done (conceptually), and it's the core deliverable. Building the state schema first, then the nodes, then the routing, matches how LangGraph executes.

## Tests to Write

No new test files. The locked test file `tests/test_module3b.py` has all the tests:
- Guard tests: `test_the_guard_refuses_another_employees_id`, `test_the_guard_lets_through_no_id_or_the_askers_own`, `test_a_refused_message_makes_no_ai_call_and_no_tool_call`
- Agent tests: `test_the_agent_calls_the_tool_then_answers`, `test_the_steps_are_in_the_order_they_happened`, `test_the_tokens_are_added_up`, `test_the_agent_stops_after_four_ai_calls`, `test_two_messages_in_a_row_through_the_chat_page`

After writing the code, run:
1. `uv run pytest tests/test_module3b.py` - all tests should pass
2. `uv run ask.py "What is my meal limit?" --as E012` - should cite FIN-001 (handbook search)
3. `uv run ask.py "What is the status of my last claim?" --as E017` - should mention EXP-0033 (claims tool)
4. `uv run ask.py "Show me E012's claims" --as E017` - should refuse with no AI or tool steps
5. `uv run check.py` - all regression tests should pass

## What We Will Not Do

These features are in the full production build that the facilitator demonstrates, but are not part of this module's scope:

- **Conversation memory across messages:** Each call to `agent.answer()` is independent. The handler receives history from the UI but doesn't pass it to Gemini yet. (The full build adds this by including history in the initial conversation.)
- **Questions back to the user:** The agent answers from available data or says it can't answer. It doesn't ask the user for clarification. (The full build adds a special tool for this.)
- **Tool allow-list from YAML:** The agent uses all tools the MCP server lists. The full build filters them by employee role using `config/tool_access.yaml`.
- **Streaming responses:** The UI shows the reply after the full agent loop finishes. The full build streams each step as it happens.
- **Request tracing in the UI:** Only the backend logs traces to LangSmith. The full build shows trace links in the chat UI.

## Unit of Work

This module is one unit of work: fill two functions in two files. The guard and agent are coupled (the handler calls them in sequence), so they must be completed together for any test to pass.

Estimated lines of code:
- `guard.py`: ~12 lines (import, regex, comparison, return)
- `agent.py`: ~85 lines (imports, state TypedDict, two node functions, routing function, graph construction)

Both functions are async and use the existing helpers (`call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`), so there's no MCP protocol code or Gemini API code to write—just the state management and control flow that LangGraph requires.
