# Context Assembly Service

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

## Roadmap
- [x] Data models and token counting
- [x] Per-source budgets with redistribution
- [x] Prompt rendering
- [x] Tests
- [ ] Real tokenizer (tiktoken)
- [ ] FastAPI endpoint `POST /assemble`
- [ ] Source adapters (vector DB, SQL, tool outputs)
- [ ] Summarize oversized items instead of dropping them