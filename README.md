# LangChain / LangGraph / LangSmith — Learning Project

A hands-on project for learning the LangChain ecosystem: building an agent with `create_agent`, giving it a real external API tool, adding short-term memory, structured output, and LangSmith tracing.

## About the agent

`main.py` implements a **Personal Chef agent** — a single-tool assistant that turns leftover ingredients into recipe ideas.

- **System prompt / role**: told to act as a personal chef — take the ingredients the user has leftover, search the web for matching recipes, and return suggestions (with full instructions if asked).
- **Model**: `gpt-4.1-mini` (OpenAI) — decides when a web search is needed and writes the final answer.
- **Tool**: `web_search`, a `@tool`-wrapped function that calls the real **Tavily Search API** with whatever query the model generates (e.g. `"recipes with leftover chicken and rice"`).
- **Memory**: an `InMemorySaver` checkpointer keyed by `thread_id`, so the agent can recall earlier turns in the same conversation (e.g. a follow-up "give me the full recipe for #2").
- **Output**: instead of a plain string, the agent is constrained to return a `RecipeResponse` — a Pydantic model containing a list of `RecipeSuggestion` objects (`name` + `description` each), validated and structured rather than free text.

Example run — input: *"I have some leftover chicken and rice. What can I make?"* — the agent calls `web_search`, reads back real search results, then returns something like:

```python
RecipeResponse(recipes=[
    RecipeSuggestion(name="Leftover Chicken Fried Rice", description="Sauté onions, mushrooms, and peas..."),
    RecipeSuggestion(name="Chicken and Rice Casserole", description="Combine chicken and rice with cream, cheese..."),
    ...
])
```

Every call is traced to LangSmith (if configured) and can be stepped through visually via LangGraph Studio.

## Project structure

```
.
├── main.py             # the agent: model + tools + memory + structured output
├── langgraph.json      # LangGraph Studio config (langgraph dev)
├── requirements.txt
└── .env                # API keys (not committed)
```

## Setup

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Create a `.env` file in the project root:

```
OPENAI_API_KEY=
TAVILY_API_KEY=

# LangSmith tracing (optional)
LANGSMITH_TRACING=true
LANGSMITH_ENDPOINT=https://eu.api.smith.langchain.com   # match your workspace's region
LANGSMITH_API_KEY=
LANGSMITH_PROJECT=
```

- `OPENAI_API_KEY` — the foundation model (`gpt-4.1-mini`) reasons over prompts and decides when to call tools.
- `TAVILY_API_KEY` — the `web_search` tool's real API, used to fetch live search results.
- `LANGSMITH_*` — optional; enables tracing every agent run to the LangSmith dashboard. No code changes needed, just these env vars. Use a **Tracing Only** key, not a Personal Access Token, and make sure `LANGSMITH_ENDPOINT` matches your workspace's region (EU workspaces 403 against the default US endpoint).

## Run

```bash
python3 main.py
```

This invokes the agent once with a hardcoded question and prints the structured response (a validated `RecipeResponse` Pydantic object, not raw text).

## LangGraph Studio (optional)

To visually step through the agent's tool-calling graph:

```bash
langgraph dev
```

Uses `langgraph.json`, which points at the `agent` object in `main.py`.

## What's implemented

- **Foundation model** — `model="gpt-4.1-mini"`, provider inferred from the model name by `init_chat_model`.
- **Tools** — `web_search`, a `@tool`-wrapped function calling the real Tavily search API.
- **Messages** — the `HumanMessage → AIMessage(tool_calls) → ToolMessage → AIMessage` loop, inspectable via `response["messages"]`.
- **Short-term memory** — `InMemorySaver` checkpointer + `thread_id`, so a conversation can be resumed across `agent.invoke()` calls.
- **Schemas / structured output** — `RecipeResponse`/`RecipeSuggestion` Pydantic models passed as `response_format`, returned as `response["structured_response"]`.
- **LangSmith tracing** — every `agent.invoke()` call traced automatically once the `LANGSMITH_*` env vars are set.
