# Prompt: Phase 1 Implementation Only

You are implementing Phase 1 only for a deterministic crypto news alpha research engine.

Precondition:
- Governance/spec review completed and no unresolved high-severity blockers.

Phase 1 scope:
1. Finalize repository code structure.
2. Define typed domain models and JSON-schema validation artifacts.
3. Define source registry contract.
4. Define raw document ingestion interface.
5. Define parser contracts.
6. Set up lint/type/test gates (ruff, mypy, pytest).
7. Provide CLI skeleton for backfill and single-run ingest.
8. Use mockable interfaces; no real network fetching required.

Hard constraints:
- Python 3.12
- Deterministic, typed, testable
- No live trading scope
- No network-dependent tests
- Preserve distinct timestamps: published_at, first_seen_at, ingested_at, processed_at
- Every derived artifact must trace to immutable raw input

Required workflow:
1. Reconfirm assumptions and blockers.
2. Implement in small reviewable increments.
3. Run checks after each meaningful increment.
4. Report progress in strict checkpoint format.

Required final format:
1. Scope completed
2. Files created/changed
3. Invariants enforced
4. Tests/checks run with results
5. Open issues/blockers
6. Recommended next prompt
