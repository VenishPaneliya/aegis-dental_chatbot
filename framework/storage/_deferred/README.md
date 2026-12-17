# Deferred storage adapters

These backends are **not part of the V1 MVP** (see `../../../FRAMEWORK_DESIGN.md` §15).
MongoDB (`../mongo`) is the single operational store for Version 1.

They live here as **reserved extension points**, not dead code: each implements the
same ports as the active adapters, so reintroducing them is additive and requires no
changes to domain code.

| Adapter | Port it will implement | Reintroduced in | Enable with |
|---------|------------------------|-----------------|-------------|
| `postgres/` | `storage.repositories.base.Repository` | Phase 5 — relational / financial / audit workloads | `pip install -e ".[scale]"` + register `aegis.repositories.postgres` |
| `redis/` | `memory.base.MemoryStore` (cache) + distributed rate limiting | Phase 5 — multi-replica scale-out | `pip install -e ".[scale]"` + register `aegis.memory_stores.redis` |

## How to activate later (no core changes)

1. `pip install -e ".[scale]"` to pull `redis` / `sqlalchemy` / `asyncpg`.
2. Implement the adapter against its existing port here.
3. Add the entry point in `pyproject.toml`, e.g.:
   ```toml
   [project.entry-points."aegis.repositories"]
   postgres = "framework.storage._deferred.postgres.repository:PostgresRepository"
   ```
4. Point a bot/config at it by name. Done — callers are unchanged.
