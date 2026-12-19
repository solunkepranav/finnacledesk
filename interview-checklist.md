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

1.The system has four layers: the chat page (UI) sends messages to main.py's FastAPI server, which calls handler.py to orchestrate the response. Handler first checks guard.py (refuses cross-employee access before any AI call), then runs agent.py - a LangGraph StateGraph with model_step, tools_step, and should_continue routing. The agent calls two MCP tools via finnacle_mcp_server (search_handbook from Module 2 and get_my_expense_claims from Module 3a), and I added finnacle_tool_router_server in Module 3b to help the agent find relevant tools through keyword scoring. Each part has one job: the guard enforces security in code, the agent loops until it has an answer or hits 4 calls, and MCP keeps tool logic separate.

2.In guard.py, refusal_for() uses regex pattern \b([A-Za-z]\d{3})\b to find all staff IDs in the message and compares them (case-insensitive) to the asker_id. If any non-asker ID appears (e.g., E017 asking about E012), it returns {"title": "Access restricted", "reason": "You can only access your own information"} before handler.py ever calls the agent - proven by test_a_refused_message_makes_no_ai_call_and_no_tool_call (model.calls == 0). In agent.py, should_continue() enforces if state["ai_calls"] >= MAX_AI_CALLS: return END, hard-stopping at 4 AI calls regardless of what the model requests - verified by test_the_agent_stops_after_four_ai_calls with a fake model that loops forever (model.calls <= 4). The get_my_expense_claims tool (Module 3a) has no employee_id input parameter - it only reads from _meta.asker_id, so the model can never request another employee's data.
3.
4.In gemini_client.py, call_gemini() retries any exception up to 3 attempts total using tenacity (stop_after_attempt(3) and wait_exponential(multiplier=1, min=1, max=4), waiting 1s then 2s between attempts). If all 3 attempts fail, it catches the exception and raises GeminiAPIError, which handler.py catches and turns into a friendly "I apologize, but I'm having trouble connecting right now..." reply without exposing internal errors. Verified via tests/test_module1.py (test_a_failure_is_retried, test_it_gives_up_after_three_attempts) - all 6 tests passed in 4.34s.
5.Only the user's message text, the conversation history (empty in Module 3b), and tool schemas go to Gemini - never raw employee data or database contents. The handbook passages and expense claims come back through tool results after the model explicitly requests them via function calls. API keys (GEMINI_API_KEY, LANGSMITH_API_KEY) stay in .env (gitignored) and are loaded via python-dotenv in gemini_client.py and model_tools.py. In handler.py, asker_id comes from the route's parsed employee_id parameter (from the UI dropdown), never from message text a user could manipulate. Test test_the_guard_refuses_another_employees_id confirms the guard blocks attempts to inject other employee IDs. The model never sees .env, database files, or internal system paths - only tool schemas, conversation, and tool-returned results.
6. Each rule is converted to a 768-dimensional vector using Gemini's embedding model (gemini-embedding-2 with task type RETRIEVAL_DOCUMENT). When a question arrives, it's embedded the same way (task type RETRIEVAL_QUERY), and ChromaDB finds the 5 closest vectors using cosine similarity (distance metric "cosine"). The score shown is 1 minus the distance, clamped to [0,1]. This finds passages by meaning, not keyword matching - "What is my meal limit?" finds FIN-001 even though it doesn't contain the word "limit". Verified: 12 rules indexed, test query scored 0.71 for best match.
7.My "What is my meal limit?" test used 826 input tokens and 292 output tokens (1,118 total) across two API calls: one for embedding the question (~50ms, minimal tokens) and one for Gemini's generation (~700ms). Total time was 1.77s (1.07s search including embedding + 0.70s generation). At Gemini pricing, embeddings are essentially free, and gemini-flash-1.5 costs roughly $0.00084 per request at these token counts. The handbook search adds latency but ensures answers are grounded in real policy documents.
8.In Module 2, I built three functions following the G.U.I.D.E. workflow documented in guide-docs/: split_into_rules() parses the markdown handbook using RULE_ID_PATTERN regex, search() embeds questions and queries ChromaDB for the top 5 matches with scores, and found_rule_ids() filters citations to prevent hallucinations. The given parts (handler.py, the embedding logic, ChromaDB setup) were unchanged. All work is in commit 2c50eaf "Module 2: answers from the handbook" - 21 files changed with full audit trail showing requirements, execution plan, and test results (6/6 unit tests passed, 12 rules indexed, FIN-001 correctly cited, FIN-099 correctly rejected).
