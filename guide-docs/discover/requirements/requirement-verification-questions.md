# Requirements Verification Questions - Module 3b

## Q1: Staff ID Pattern Matching
When checking for another employee's ID in the guard, should the pattern match exactly "E" followed by digits (E012, e012), or should it also catch partial patterns like "employee 012" or "staff 012"?

**Options:**
- A. Match only the exact pattern: letter E (case-insensitive) followed by digits (e.g., E012, e012, E017)
- B. Also match variations like "employee 012", "staff 012", "ID 012"
- C. Match any mention of digits that could be an ID (012, 17, etc.)
- D. Other (please describe)

**Recommended:** A - The test file shows examples like "E012's claims" and "e012's claims", suggesting the exact E-prefix pattern. This is precise and avoids false positives.

[Answer]: A

---

## Q2: Guard Refusal Message Tone
What tone should the guard's refusal message take when rejecting a request about another employee's data?

**Options:**
- A. Formal and policy-focused: "Access denied. You cannot view other employees' expense claims per company policy."
- B. Helpful and explanatory: "For privacy reasons, you can only view your own expense claims. Please contact Finance if you need information about other employees."
- C. Brief and direct: "You can only access your own claims."
- D. Other (please describe)

**Recommended:** B - It explains why (privacy), tells the employee what they can do (view their own), and offers an alternative (contact Finance). This is clearer for someone learning the system.

[Answer]: B

---

## Q3: Agent Loop Termination
When the agent reaches MAX_AI_CALLS (4 calls), should it:

**Options:**
- A. Return with an empty reply ("") and all the steps collected so far
- B. Return with a default message like "I need more steps to answer this. Please contact Finance."
- C. Return with whatever partial text the model provided in earlier calls
- D. Other (please describe)

**Recommended:** A - The test expects `result["reply"]` to be `""` when stopping at the limit. The handler already has a fallback: if reply is empty, it shows "I couldn't answer that here. Please contact the Finance team."

[Answer]: A

---

## Q4: Tool Call Error Handling
If a tool call fails (raises an exception), should the agent:

**Options:**
- A. Stop immediately and return an error state
- B. Pass the error back to the model as a tool result, letting the model decide what to do next
- C. Skip the failed tool and continue with other tool calls
- D. Other (please describe)

**Recommended:** B - `model_tools.tool_reply()` accepts `(tool_call, result_or_error)` tuples and formats errors into Gemini's expected structure. This lets the model see the failure and potentially try a different approach or answer from what it has.

[Answer]: Tell the model. The given tool_reply() and tool_step() already handle a failed tool.

---

## Q5: State Structure for LangGraph
What fields should the agent's state TypedDict contain?

**Options:**
- A. Minimal: conversation (list of Content), tools (list), asker_id (str), reply (str), and counters
- B. Everything returned: conversation, tools, asker_id, reply, steps, ai_calls, tokens, tool_results
- C. Only what changes: conversation and reply; compute the rest at the end
- D. Other (please describe)

**Recommended:** B - The state needs all these fields because nodes add to `steps` and `tool_results` as they go, and the final result comes directly from the state. The edge checks `ai_calls` to decide whether to stop.

[Answer]: B - The state needs all these fields because nodes add to `steps` and `tool_results` as they go, and the final result comes directly from the state. The edge checks `ai_calls` to decide whether to stop.

---

## Q6: LangGraph Routing Logic
After the model step, the routing edge should send the work to the tool step if:

**Options:**
- A. The model's response has tool_calls AND ai_calls < MAX_AI_CALLS
- B. The model's response has tool_calls (regardless of call count; the tool step can check the limit)
- C. The model's response has tool_calls AND ai_calls <= MAX_AI_CALLS (allowing one more call after the 4th)
- D. Other (please describe)

**Recommended:** A - The agent must stop after at most 4 AI calls. If we've made 4 calls and the model still asks for tools, we've hit the limit and should end, not make a 5th call. The edge enforces this by checking `ai_calls < MAX_AI_CALLS` before routing to tools.

[Answer]: A - The agent must stop after at most 4 AI calls. If we've made 4 calls and the model still asks for tools, we've hit the limit and should end, not make a 5th call. The edge enforces this by checking `ai_calls < MAX_AI_CALLS` before routing to tools.

---

## Assumptions

1. **Staff ID format:** All employee IDs in the system follow the pattern of one letter (E) followed by digits (012, 017). The CSV file `data/employees.csv` confirms this.

2. **Case insensitivity for guard:** The test shows "e012" (lowercase) should also be caught. The guard will use case-insensitive pattern matching.

3. **Exact ID match only:** The asker can mention their own ID (E017 asking about E017) without being refused. Only IDs that differ from the asker's are blocked.

4. **No conversation memory:** This module does not keep history across messages. Each call to `agent.answer()` is independent. (The full build adds memory; it's not in this module's scope.)

5. **Tools list from MCP:** The agent gets the available tools by calling `model_tools.list_tools(session)` at the start, which queries the MCP server for its current tool list.

6. **LangGraph version:** `langgraph==1.2.16` is pinned in `pyproject.toml`. The API for StateGraph, nodes, edges, and compilation is used as documented for that version.
