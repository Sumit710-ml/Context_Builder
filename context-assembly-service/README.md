# Context Assembly Service
![tests](https://github.com/Sumit710-ml/context-assembly-service/actions/workflows/tests.yml/badge.svg)

Dynamic context builder that budgets tokens across memory, docs and tools per request.

> Context engineering beats prompt tweaking in production.

## The problem
An LLM can only read a limited number of tokens per request. This project decides
what goes in and what gets cut, under a fixed token budget.

## How it works
1. Collect candidate `ContextItem`s (system, memory, docs, tools) with relevance scores
2. Count tokens for each item
3. Split the budget across sources; unused budget flows to sources that need more
4. Within each source, keep the highest-scoring items that fit
5. Render the kept items into one prompt string

## Architecture
```mermaid
flowchart TD
    A["User question"] --> B["Retrievers: memory, docs, tools"]
    B --> C["ContextItems with scores"]
    C --> D["Count tokens"]
    D --> E["Allocate budget per source"]
    E --> F["Select by score per token"]
    F --> G{"truncate on?"}
    G -- yes --> H["Shorten leftover items"]
    G -- no --> I["Render prompt"]
    H --> I
    I --> J["LLM"]
```

## Project structure
```
src/context_assembler/
├── models.py      # ContextItem and SourceType
├── tokens.py      # token counting
├── budget.py      # budget split and redistribution
├── assembler.py   # selection and the main assemble() pipeline
└── render.py      # builds the final prompt string
tests/             # pytest suite
```

## Run tests
```
pip install pytest
pytest
```
## Run the API
```
pip install -r requirements.txt
cd src
uvicorn context_assembler.api:app --reload
```
Open http://127.0.0.1:8000/docs and try `POST /assemble/query`:
```json
{
  "query": "how to split token budget",
  "total_budget": 60,
  "system": ["You are a helpful assistant."],
  "memory": ["User asked about token budget before"],
  "docs": ["A token budget limits how many tokens a model can read",
           "Cooking pasta takes ten minutes"]
}
```
Set `"truncate": true` to shorten oversized items instead of dropping them.

## Roadmap
- [x] Data models and token counting (tiktoken with fallback)
- [x] Per-source budgets with redistribution of unused tokens
- [x] Value-density ranking (score per token)
- [x] Prompt rendering
- [x] Keyword-relevance adapters
- [x] FastAPI endpoints: `/assemble` and `/assemble/query`
- [x] Optional truncation of oversized items
- [x] Pytest suite
- [ ] Explain mode (reason for every kept/dropped item)
- [ ] Vector database adapter (embeddings instead of keywords)
- [ ] Summarize oversized items instead of cutting them