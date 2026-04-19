# Deterministic Crypto News Alpha Research Engine

## Purpose
This repository hosts a deterministic research system to test one question:
- Do public, crypto-relevant information events create short-horizon spot alpha?

The system is explicitly designed for research-grade data integrity, reproducible experiments, and defensible evaluation. It is not an execution system.

## Scope (v1 research scope)
- Source governance and source registry contracts
- Immutable raw document capture and timestamp integrity
- Deterministic parsing and event-candidate extraction interfaces
- Event clustering and provenance tracking (phased)
- Replayable evaluation framework with baseline comparisons
- CLI workflows for backfill and single-run ingest (phased)

## Non-goals (strict)
- Live trading
- Exchange execution adapters
- Leverage/margin logic
- Autonomous deployment for order routing
- Production signal-driven portfolio management
- Model training pipelines in this initial scaffold phase

## Timing integrity requirements
The following timestamps must remain distinct and never be overwritten:
- `published_at`: publisher-declared publication time (if available)
- `first_seen_at`: first time our system can verify it observed the content
- `ingested_at`: time raw artifact was persisted by ingestion subsystem
- `processed_at`: time downstream processing step completed

Research integrity depends on preserving this ordering without hindsight edits.

## High-level architecture
1. Source governance layer
   - Controlled source inclusion policy and source metadata
2. Ingestion layer
   - Immutable raw capture, content hash, retrieval metadata, chain-of-custody
3. Parsing layer
   - Deterministic parsers producing typed parsed artifacts
4. Event layer (phased)
   - Event candidates, clustering, normalized market-relevant events
5. Evaluation layer (phased)
   - Event-study backtests with strict anti-leakage constraints and baselines

## Phased delivery plan
- Phase 0: Governance/spec scaffold (this session)
- Phase 1: Typed schemas/contracts + CLI skeleton + quality gates
- Phase 2: Ingestion + parser implementations (mock/network-isolated tests)
- Phase 3: Clustering + event extraction contracts and first implementation
- Phase 4: Evaluation/replay engine with baseline benchmarks
- Future: Optional extensions outside v1 research scope, gated by governance

## Repository layout
- `README.md` project entrypoint
- `AGENTS.md` required workflow for coding agents
- `CONTRIBUTING.md` contribution and review rules
- `docs/adr/` architecture decision records
- `prompts/` reusable prompts for governance and phase execution
- `specs/` normative specifications and runbooks
- `schemas/` JSON schemas and contract artifacts (future files)
- `src/` implementation code (future files)
- `tests/` deterministic test suites (future files)

## Development principles
- Specs and governance before implementation
- Deterministic behavior over convenience
- Typed models and explicit contracts
- Immutable provenance and traceability for every derived artifact
- Small, reviewable, reversible diffs
- No hidden assumptions: unresolved ambiguity must be surfaced explicitly
