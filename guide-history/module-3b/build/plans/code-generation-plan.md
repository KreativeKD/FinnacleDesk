# Code Generation Plan - Module 3b: The Guard and the Agent

## guard.py

- [x] **Step 1:** Import `re` module at the top of the file
- [x] **Step 2:** Remove the NotImplementedError line from `refusal_for()`
- [x] **Step 3:** Find all staff IDs in the text using `re.findall(r'\bE\d+\b', text, re.IGNORECASE)`
- [x] **Step 4:** Convert asker_id to uppercase for case-insensitive comparison
- [x] **Step 5:** Check each found ID (uppercased) against the asker's ID: if any differs, return the refusal dict
- [x] **Step 6:** If no other employee's ID is found, return None
- [x] **Step 7:** Run `uv run pytest tests/test_module3b.py::test_the_guard_refuses_another_employees_id -v` to verify refusals work
- [x] **Step 8:** Run `uv run pytest tests/test_module3b.py::test_the_guard_lets_through_no_id_or_the_askers_own -v` to verify non-refusals work
- [ ] **Step 7:** Run `uv run pytest tests/test_module3b.py::test_the_guard_refuses_another_employees_id -v` to verify refusals work
- [ ] **Step 8:** Run `uv run pytest tests/test_module3b.py::test_the_guard_lets_through_no_id_or_the_askers_own -v` to verify non-refusals work

## agent.py

- [x] **Step 9:** Add imports: `StateGraph, END` from langgraph.graph, `TypedDict` from typing, `types` from google.genai, `time`, and all five helpers from model_tools
- [x] **Step 10:** Define the `AgentState` TypedDict with 10 fields: `conversation` (list), `tools` (list), `asker_id` (str), `reply` (str), `steps` (list), `ai_calls` (int), `input_tokens` (int), `output_tokens` (int), `total_tokens` (int), `tool_results` (list)
- [x] **Step 11:** Write the `model_node(state: AgentState)` async function: call `await call_model(state["conversation"], state["tools"])`, extract the result fields, increment `ai_calls`, update token counters, append the model's Content to conversation, append `ai_step()` to steps, store reply text, return the updated fields dict
- [x] **Step 12:** Write the `tool_node(state: AgentState, session: ClientSession)` async function: get the last message's tool calls from conversation, loop over each call, call `await call_tool(session, call.name, call.args, state["asker_id"])` inside try/except, record timing, append `{"name": name, "data": result}` to tool_results, append `tool_step()` to steps, build the tool_reply message and append to conversation, return the updated fields dict
- [x] **Step 13:** Write the `should_continue(state: AgentState)` function: get the last message from conversation, check if it has tool calls AND `state["ai_calls"] < MAX_AI_CALLS`, return "tools" if true else END
- [x] **Step 14:** Write the main `answer()` async function body: fetch tools using `await list_tools(session)`, create initial state with user message in conversation, build the StateGraph with AgentState as schema
- [x] **Step 15:** Add both nodes to the graph: `graph.add_node("model", model_node)` and a lambda wrapper for tool_node that passes session, `graph.add_node("tools", lambda s: await tool_node(s, session))`
- [x] **Step 16:** Set the entry point to "model", add conditional edge from "model" using `should_continue`, add edge from "tools" back to "model"
- [x] **Step 17:** Compile the graph and invoke it with the initial state, extract the final state
- [x] **Step 18:** Return a dict with the 9 fields the handler expects: reply, steps, ai_calls, input_tokens, output_tokens, total_tokens, tool_results (and any other fields from state)
- [x] **Step 19:** Run `uv run pytest tests/test_module3b.py::test_the_agent_calls_the_tool_then_answers -v` to verify basic agent loop works
- [x] **Step 20:** Run `uv run pytest tests/test_module3b.py::test_the_steps_are_in_the_order_they_happened -v` to verify step ordering
- [x] **Step 21:** Run `uv run pytest tests/test_module3b.py::test_the_tokens_are_added_up -v` to verify token accumulation
- [x] **Step 22:** Run `uv run pytest tests/test_module3b.py::test_the_agent_stops_after_four_ai_calls -v` to verify the 4-call limit
- [x] **Step 23:** Run `uv run pytest tests/test_module3b.py::test_a_refused_message_makes_no_ai_call_and_no_tool_call -v` to verify guard integration
- [x] **Step 24:** Run `uv run pytest tests/test_module3b.py::test_two_messages_in_a_row_through_the_chat_page -v` to verify chat route integration

## Final Integration Tests

- [x] **Step 25:** Run `uv run pytest tests/test_module3b.py` to verify all tests pass together
- [ ] **Step 26:** Run `uv run ask.py "What is my meal limit?" --as E012` and verify the reply cites FIN-001
- [ ] **Step 27:** Run `uv run ask.py "What is the status of my last claim?" --as E017` and verify the reply mentions only EXP-0033
- [x] **Step 28:** Run `uv run ask.py "Show me E012's claims" --as E017` and verify it's refused with steps showing `["refusal"]` only
- [ ] **Step 29:** Run `uv run check.py` and verify every check passes (regression test)

## Notes

- **LangGraph version:** Ensure we're using the API for langgraph 1.2.16 (from pyproject.toml). The key patterns: `StateGraph(state_schema)`, `.add_node(name, func)`, `.add_conditional_edges(source, router)`, `.add_edge(source, target)`, `.set_entry_point(name)`, `.compile()`, `.invoke(state)`.

- **Async context:** The tool_node needs the MCP session to call tools, but LangGraph nodes take only state. Solution: wrap it in a lambda or partial that captures `session` from the outer scope.

- **State updates:** Each node returns a dict with only the fields that changed. LangGraph automatically merges these into the state. For list fields like `steps`, we append by returning `{"steps": state["steps"] + [new_step]}`.

- **Error handling:** The tool_node catches exceptions from `call_tool()` and passes them to `tool_reply()`, which formats them for Gemini. The model sees the error and can respond accordingly.

- **Testing strategy:** Test guard functions first (simpler), then agent step by step (basic loop, ordering, tokens, limit), then integration (handler, CLI, regression).
