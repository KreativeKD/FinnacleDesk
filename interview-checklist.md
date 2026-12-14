# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.

1. Module 1: We worked with the chat interface, the model part and the tracking part in this module. Exponential handling, error handling and no of retries(3) were handled in this module. We made sure that the time of the input and output are recorded in order to make sure that the message obtained is within the time limit.
Module 3a: We implemented a small MCP system within our project. The client/host prompts to the server, the server decided which tool is to be used (gemini call 1). The database is queried accordingly. Once the query results are obtained, (gemini call 2) Gemini curates it to a response in better written language (English).
Module 3b: A 3-node LangGraph (StateGraph) set up was added to the architecture. The agent is a LangGraph StateGraph with three components: a model node (calls Gemini), a tool node (calls MCP tools), and a routing edge after the model that decides whether to loop back through tools or end. The imput prompt is sent to Gemini, the tool is decided, database is queried and the query result is curated and provided to us.
Model 6: At this point, we have the complete architecture with us. The system has tests, evals, the model, the tools, the knowledge, the chat page, MCP tools, approvals and records. Tests are used to check the working of the tools. Evals are used to check whether the AI answers the questions correctly. The model analyses the question and acts accordingly. The tools are used to lookup from the database. The knowledge is used to answer policy related questions. The chat page acts as an interface with the user. The MCP tools are used for a small (client server set up). The approvals used to approve the employee claims that have been referred for a check and records hod the database.

2. Module 2: Using the citations (that the model provides when along with the answer of our question), the work of AI can be cross-checked. The AI cites, from where it has fetched the answer, and we can confirm the same.

3. Module 3a: The agent is not allowed to access the data base itself. The agent does not have any details of the employee himself. The details are accessed using queries, where the agent is not involved, this is enforced using the guardrails. 
Module 3b: The agent is not allowed to share other employees' details with the current user to ensure privacy and security. The agent is allowed only 4 Gemini calls to answer to the request beyond which the response is terminated to make sure it does not roop forever. The tools must know the asker id as it is essential to fetch the data.
Module 4: The agent is not allowed to decide every thing on its own, in case the rules fail, it has to refuse the claim and in case the amount is too high, it can not decide on its own, it has to pass the decision to the manager. This is enforced using the rules in the claim_rules.py. The agent has to compulsorily follow the specified rules and not look into the prompts or illegal instructions provided bu the user in order to avoid prompt injection. 
Module 5: The agent is not allowed to sign, make token, verify or record decisions. We ensure this by making sure the agent has no access to either the database or the keys involved in the process. 

4. Module 1: The maximum number of tries are 3 after which the error is flagged. The time is also recorded. When the model's API fails or limits me, the interface flags a message that the Model shall flag the issue to the user with certain message format. 

5. Module 1: The input or the query sent by the user to the ai model via the api is sent to the model along with the system instructions. We have the api keys for gemini and langsmith that have already been stored in the .env for local usage.
Module 3a: The prompt sent by the user and the rules or handbook that needs to be followed goes to the model. The model does not have access to the database. 

6. Module 2: We worked with the building a kind of RAG system. Using the the corpus, the text was divided into chunks which was further converted into embeddings and vectors. The division of chunks was done on the basis of rules and the bold markers. Chunks were converted to embeddings using the embedding model. The Cosine algorithm was used to find the top k nearest answers.
Module 3b: The data structures Graphs and nodes are used here (LangGraph). The agent is a LangGraph StateGraph with three components: a model node (calls Gemini), a tool node (calls MCP tools), and a routing edge after the model that decides whether to loop back through tools or end.
Module 4: Uses a decision tree in order to decide the final output that is to be sent to the end user and to decide the further actions.
Module 5: We used SQLite here in order to store the decision status of the claim. We also used hashing in HMAC SHA256. A token is generated using the claim id (fetched from the database), the approval status (approve or reject), the unix data stamp and the sign. The sign is generated using the HMAC SHA256 that uses a key known only to the manager. Since the key is known only the the manager, the link can not be broken and reused for approving the claims illegaly. The database is modified accordingly based on the option selected by the manager (i.e. reject or approve).


7. Module 1: 1 answer costs usage of input tokens (query) and output tokens (answers) from the gemini ai api. Langsmith tokens are used on every activity performed to log each and every action. 
Module 2: The answer costs some 700-900 tokens and it takes around 120ms for answering.
Module 3: The answer costs some 800-900 tokens and it takes around 150ms to answer.
Module 4: One answer costs some tokens and takes less than 200ms for an overall lookup. 
Module 6: On running evals with MODEL_MODE=live, some time is consumed and many tokens are burnt as there are many calls that are made. But on running evals with MODEL_MODE=replay, not tokens are used and is quite quick as actual gemini calls are not made and we only look up in to the recordings already stored. 

8. Module 1: We built an interface that sends the inputs or questions to the model using the gemini api, fetches its response and shows that to the user. It also handles logs, timing issues errors and failure. 
Module 2: We built a closed system that answers questions based on the rules mentioned in the corpus document fed to the model. The document was divided into chunks and then into embeddings. Based on the distance of an embedding from the chunk embedding, the solution is decided and mentioned.
Module 3a: An MCP tool was built that helps fetch the user's claims from the database based on the question asked by the user.
Module 3b: A Setup was built that uses LangGraph and the 3 nodes to perform the various steps in order by the tools and the models. Gemini identifies which tool must be used for querying the database. The response obtained is again sent to Gemini in order to curate it into a perfect response for the user. 
Module 4: We added a function that defines the rules using the rules sheet. This functionality prevents the user from getting illegal claims from the company. In this module, I rejected Kiro's suggestion of checking all of the rules even after one of them is rejected. 
Module 5: In this module, we worked on handling the requests sent to the manager for approval. The requests sent to the manager for the approval must be authenticated and it should not be possible to replicate it illegally. We wrote 4 functions to build an approval link for the manager that has 4 parts. The first function generates a signature, second function makes a token (claim_id, approve/reject, unix datastamp, sign), a function that validates a token (detects incorrect or illegal modifications in the link) and a funtion that records the decision of the manager in the claims database.
Module 6: We added 2 secenarios for the purpose of evaluation (evals) by github during the integration phase. The 2 scenarios were added in the scenarios.yaml within the evals folder. 

