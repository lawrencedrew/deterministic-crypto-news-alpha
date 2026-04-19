# Runbook: Release Gates

## Purpose
Define mandatory criteria to advance from one phase to the next.

## Gate 0 -> 1: Governance gate
Must be true:
- Core specs exist and are internally consistent
- Non-goals explicitly documented
- Agent workflow and reporting rules defined

## Gate 1 -> 2: Schema gate
Must be true:
- Canonical typed models implemented
- JSON schemas generated/validated
- Source/ingestion/parser contracts test-covered
- Lint, typecheck, tests all passing

## Gate 2 -> 3: Implementation gate (ingestion/parsing)
Must be true:
- Immutable raw capture verified
- Timestamp invariants enforced by tests
- Deterministic parser behavior confirmed on fixtures
- No required test relies on external network

## Gate 3 -> 4: Event modeling gate
Must be true:
- Clustering retains full provenance
- Event/entity invariants validated
- Abstention/no-signal pathways represented in contracts

## Gate 4 -> research report readiness: Evaluation gate
Must be true:
- Event-study evaluator reproducible on frozen datasets
- Baseline comparisons included in all reported metrics
- Leakage/hindsight checks automated and passing
- Replay outputs stable across reruns

## Universal no-go conditions
- Any introduction of live trading/execution behavior
- Failing deterministic tests
- Unresolved high-severity governance contradictions

## Hardening verification (post-Phase-4)
- Run strict verification per `specs/runbooks/replay-hardening.md`.
