# Aegis

A modular, extensible AI chatbot framework. A chatbot is **configuration, not code** —
wire interchangeable LLM, memory, tool, RAG, and workflow components from a single
declarative bot definition.

See [`../FRAMEWORK_DESIGN.md`](../FRAMEWORK_DESIGN.md) for the full architecture blueprint.

## V1 architecture (MVP)

Version 1 uses a deliberately small **two-store** architecture (see `../FRAMEWORK_DESIGN.md` §5.10, §15):

- **MongoDB** — the single primary operational database (users, conversations, sessions, workflow/agent state, project configs, business records, resource ledger).
- **Vector DB (Qdrant by default; ChromaDB alternative)** — used **only** for RAG (embeddings, chunks, knowledge base).

PostgreSQL and Redis are **not** in the MVP. They remain reserved extension points
(`framework/storage/_deferred/`, the `scale` extra) for later phases — reintroducing
them is additive behind the existing repository/memory ports.

## Quick start (dev)

```bash
# spin up the V1 dev stack (api + mongodb + qdrant)
docker compose up

# or install locally (motor/MongoDB is a core dep; rag pulls Qdrant)
pip install -e ".[dev,openai,anthropic,rag]"
make test
```

## Defining a bot

Bots live in [`bots/`](bots/) as YAML. Each file selects components by name —
no core code changes needed:

```yaml
# bots/customer_support.yaml
llm:    { provider: anthropic, model: claude-opus-4-8 }
memory: { short_term: mongo, episodic: qdrant }
tools:  [search, db_query, email]
agent:  react
```

## Extending

Aegis discovers extensions via Python entry points (see `pyproject.toml`).
Implement a port (`framework/<module>/base.py`), register under the matching
`aegis.*` group, and reference it by name in a bot config. Each port ships a
contract test in `tests/contract/` that your implementation must pass.

## Layout

| Path | Purpose |
|------|---------|
| `framework/core` | DI, config, shared types, errors (no upward deps) |
| `framework/llms` … `framework/security` | One capability per module, each behind a port |
| `framework/orchestrator.py` | Composition root — assembles a bot from its definition |
| `framework/storage/mongo` | V1 primary operational store (Motor) |
| `framework/storage/_deferred` | Reserved Postgres/Redis adapters (later phases) |
| `bots/` | Example declarative bot definitions |
| `plugins/` | Third-party extension packages |
| `tests/contract` | Conformance suites guaranteeing swappability |
| `deploy/` | Docker / Helm / Terraform |
