# Roadmap Specification

## Phase 0: Governance/spec scaffold
Deliverables:
- Repository structure and normative specs
- Agent/developer workflow rules
- Runbooks and release gates

Exit criteria:
- Specs internally consistent and actionable

## Phase 1: Schemas/contracts/CLI skeleton
Deliverables:
- Typed domain models and JSON schemas
- Source registry contract
- Ingestion and parser interfaces
- CLI entrypoints for backfill/single-run ingest
- Lint/type/test tooling gates

Exit criteria:
- Deterministic tests, lint, typecheck passing
- No live-fetch dependency in required tests

## Phase 2: Ingestion and parsing implementation
Deliverables:
- Raw document ingestion implementation
- Deterministic parser implementations for prioritized source types
- Provenance and timestamp invariants enforced in code

## Phase 3: Clustering and event extraction
Deliverables:
- EventCandidate to MarketEvent clustering pipeline
- AssetImpact extraction contracts and first implementation
- Duplicate story handling with retained provenance graph

## Phase 4: Evaluation and replay
Deliverables:
- Event-study evaluator
- Baseline benchmark suite
- Replay framework with immutable dataset references

## Future phases (outside v1 research scope)
Potential future work (explicitly deferred):
- Advanced model training pipelines
- Productionized forecasting services
- Any trading/execution system (requires new governance and likely separate repo)
