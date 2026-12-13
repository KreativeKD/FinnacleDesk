# Requirements - Module 3b: The Guard and the Agent

## Goal
Add a guard that blocks questions about other employees' claims before any AI call, and an agentic loop where Gemini decides which tools to call, the desk executes them, and Gemini answers from the results. Both guardrails—refusing cross-employee requests and stopping after 4 AI calls—are enforced in code, not just in the prompt.

## Functional Requirements

### FR1: Staff ID Pattern Detection
The guard uses a regular expression to find staff IDs in the message text. The pattern matches the letter E (case-insensitive) followed by digits: E012, e012, E017, etc.

**Test:** `test_the_guard_refuses_another_employees_id()` checks "Show me E012's claims", "show me e012's claims", and "What did E013 claim?" when asked by E017.

### FR2: Refusal for Other Employees' IDs
If the message contains a staff ID that differs from the asker's ID, `guard.refusal_for()` returns a dict with `{"title": "...", "reason": "..."}`. The title is short (like "Privacy restriction"), and the reason explains that the employee can only view their own claims and should contact Finance for other requests.

**Test:** `test_the_guard_refuses_another_employees_id()` checks the refusal dict has both `title` and `reason` keys with values.

### FR3: Allow Asker's Own ID or No ID
If the message contains no staff ID, or only the asker's own ID (E017 asking about E017), the guard returns `None`, meaning the message can proceed to the agent.

**Test:** `test_the_guard_lets_through_no_id_or_the_askers_own()` checks "What is the status of my last claim?", "Show me E017's claims", "show me e017's claims" for asker E017.

### FR4: Handler Integration
`handler.handle()` already calls `guard.refusal_for(text, asker_id)` before the agent. If it returns a refusal, the handler stops immediately with a refusal step, making no AI call and no tool call.

**Test:** `test_a_refused_message_makes_no_ai_call_and_no_tool_call()` checks a refused message shows only `["refusal"]` in steps, and the fake model's call count is 0.

### FR5: LangGraph StateGraph Structure
The agent is a LangGraph `StateGraph` with three components: a model node (calls Gemini), a tool node (calls MCP tools), and a routing edge after the model that decides whether to loop back through tools or end.

**Test:** `test_the_agent_calls_the_tool_then_answers()` and `test_the_steps_are_in_the_order_they_happened()` check the agent runs multiple AI and tool calls in sequence.

### FR6: State Schema
The state is a TypedDict with these fields: `conversation` (list of Gemini Content objects), `tools` (list of tool schemas), `asker_id` (str), `reply` (str), `steps` (list of step dicts), `ai_calls` (int), `input_tokens` (int), `output_tokens` (int), `total_tokens` (int), and `tool_results` (list of name/data dicts). State changes only happen inside nodes, never in edges.

**Test:** `test_the_agent_calls_the_tool_then_answers()` checks `result["reply"]`, `result["ai_calls"]`, and `result["tool_results"]`. `test_the_tokens_are_added_up()` checks token counts.

### FR7: Model Node
The model node calls `await model_tools.call_model(state["conversation"], state["tools"])`. It increments `ai_calls`, appends Gemini's Content to the conversation, updates the token counts, appends an ai_step to `steps`, and stores the reply text. The function returns the updated state dict (LangGraph merges it).

**Test:** `test_the_steps_are_in_the_order_they_happened()` checks "ai" steps appear. `test_the_tokens_are_added_up()` checks tokens accumulate across two AI calls (200 input, 40 output, 240 total).

### FR8: Tool Node
The tool node runs every tool call Gemini requested. For each one, it calls `await model_tools.call_tool(session, call.name, call.args, state["asker_id"])`, catching exceptions. It records each result (or error) in `tool_results` as `{"name": name, "data": result}`, appends a tool_step to `steps`, and builds the tool reply message for Gemini using `model_tools.tool_reply(calls_and_results)`. The function returns the updated state.

**Test:** `test_the_agent_calls_the_tool_then_answers()` checks `tool_results` contains the claims tool's data. The locked test's fake model requests `get_my_expense_claims` once; the tool node calls it.

### FR9: Routing Edge
After the model node, a conditional edge checks: if Gemini returned tool calls AND `ai_calls < MAX_AI_CALLS`, route to the tool node; otherwise route to END. After the tool node, an unconditional edge routes back to the model node.

**Test:** `test_the_agent_stops_after_four_ai_calls()` uses a fake model that requests tools 100 times. The agent stops when `ai_calls` reaches 4, and `model.calls` is at most 4.

### FR10: Graph Compilation and Execution
`agent.answer()` compiles the graph with `graph.compile()`, then invokes it with the initial state (conversation starting with the user's message, tools fetched from the MCP session, asker_id, and counters at zero). The final state's fields are returned as a dict.

**Test:** `test_the_agent_calls_the_tool_then_answers()` and all other tests run `agent.answer()` and check its return value.

### FR11: Empty Reply at Limit
If the agent stops because it hit `MAX_AI_CALLS` without Gemini finishing, the reply is an empty string. The handler's existing fallback shows "I couldn't answer that here. Please contact the Finance team."

**Test:** `test_the_agent_stops_after_four_ai_calls()` doesn't assert the reply content, but the handler in `handler.py` already has `FINANCE_TEAM_REPLY` for empty replies.

### FR12: Steps in Execution Order
The `steps` list shows AI calls and tool calls in the order they happened: `["ai", "tool", "ai"]` for one tool call, or `["ai", "tool", "ai", "tool", "ai"]` for two, etc.

**Test:** `test_the_steps_are_in_the_order_they_happened()` checks the kinds list equals `["ai", "tool", "ai"]`.

### FR13: Chat Route Integration
The agent works through `handler.handle()`, which is called by `main.py`'s `/api/chat` route. Each HTTP request gets its own MCP connection via `run_with_mcp()`. Two messages in a row each create a new connection and run successfully.

**Test:** `test_two_messages_in_a_row_through_the_chat_page()` posts to `/api/chat` twice, checking both replies mention EXP-0033.

## Guardrails

**G1: Cross-Employee Data Blocked Before AI**  
A message mentioning another employee's ID is refused by the guard before `agent.answer()` is called. The AI model never sees the question, so it cannot be prompt-injected into revealing data.

*Enforcement:* `handler.handle()` checks `guard.refusal_for()` and returns immediately if it's not None. The guard uses `re.findall(r'\bE\d+\b', text, re.IGNORECASE)` to find all staff IDs, then checks if any differ from `asker_id` (also case-insensitive). Test: `test_a_refused_message_makes_no_ai_call_and_no_tool_call()` confirms the model's call count is 0 for a refused message.

**G2: Maximum AI Calls Enforced**  
The agent stops after at most 4 calls to Gemini, even if Gemini keeps requesting tools. This prevents a confused or looping model from spending money.

*Enforcement:* `MAX_AI_CALLS = 4` is a module constant. The routing edge checks `state["ai_calls"] < MAX_AI_CALLS` before routing to tools; if the count is already 4, the graph ends instead. Test: `test_the_agent_stops_after_four_ai_calls()` uses a fake model that never stops asking for tools, and verifies `model.calls <= 4`.

**G3: State Changes in Nodes Only**  
LangGraph ignores state changes made in edge functions. All updates to `conversation`, `steps`, `reply`, counters, and `tool_results` happen inside the model node or tool node, never in the routing edge.

*Enforcement:* The model node and tool node are async functions that return a dict of updated fields. The edge is a simple function that returns a string ("tools" or END constant). Test: `test_the_agent_calls_the_tool_then_answers()` checks `result["reply"]` has the expected text; if state were changed in an edge, the reply would be missing.

**G4: Asker ID Passed to Tools**  
The tool node passes `state["asker_id"]` to every tool call via `call_tool(session, name, args, asker_id)`. This ensures the MCP server knows who is asking, maintaining the data isolation from module 3a.

*Enforcement:* The tool node loops over tool calls and passes `state["asker_id"]` to each. The MCP runtime puts this in request meta, and the tool reads it. Test: `test_the_agent_calls_the_tool_then_answers()` checks the returned claims belong to E017 (claim_id EXP-0033).

## How Each Requirement Will Be Tested

| Requirement | Test Method |
|---|---|
| FR1–FR3 | `uv run pytest tests/test_module3b.py::test_the_guard_refuses_another_employees_id` and `::test_the_guard_lets_through_no_id_or_the_askers_own` |
| FR4 | `uv run pytest tests/test_module3b.py::test_a_refused_message_makes_no_ai_call_and_no_tool_call` |
| FR5–FR13 | `uv run pytest tests/test_module3b.py::test_the_agent_calls_the_tool_then_answers`, `::test_the_steps_are_in_the_order_they_happened`, `::test_the_tokens_are_added_up`, `::test_the_agent_stops_after_four_ai_calls`, `::test_two_messages_in_a_row_through_the_chat_page` |
| G1 | `uv run pytest tests/test_module3b.py::test_a_refused_message_makes_no_ai_call_and_no_tool_call` |
| G2 | `uv run pytest tests/test_module3b.py::test_the_agent_stops_after_four_ai_calls` |
| G3 | `uv run pytest tests/test_module3b.py::test_the_agent_calls_the_tool_then_answers` (reply is present) |
| G4 | `uv run pytest tests/test_module3b.py::test_the_agent_calls_the_tool_then_answers` (E017's claims returned) |

**Integration:** 
- `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001 (searches handbook)
- `uv run ask.py "What is the status of my last claim?" --as E017` mentions EXP-0033 only (gets claims)
- `uv run ask.py "Show me E012's claims" --as E017` is refused with no AI or tool call

**Regression:** `uv run check.py` confirms modules 1 and 2 still work.
