# System Specification

## Objective
Determine whether public crypto-relevant information events produce exploitable short-horizon spot alpha under strict anti-leakage research conditions.

## Explicit non-goals
- Live order execution
- Exchange account integration
- Leverage/margin management
- Autonomous trading deployment
- Production model-serving for execution decisions

## Component boundaries
1. Source Governance
   - Defines admissible sources and metadata requirements.
2. Ingestion
   - Captures immutable raw artifacts with chain-of-custody metadata.
3. Parsing
   - Produces deterministic typed parsed outputs from raw artifacts.
4. Event Modeling (phased)
   - Converts parsed outputs to event candidates and clustered market events.
5. Evaluation (phased)
   - Event-study and baseline benchmarking with replayability.

## Data integrity boundaries
- Raw artifacts are immutable and content-addressed.
- Derived artifacts must reference parent artifact IDs/hashes.
- Timestamp fields are distinct and semantically constrained.

## Phased implementation scope
- Phase 0: Governance/spec scaffold (docs only)
- Phase 1: Schemas/contracts/typed models/CLI skeleton/check gates
- Phase 2: Ingestion and parser implementations (deterministic, mock-tested)
- Phase 3: Event clustering and market event normalization
- Phase 4: Evaluation and replay engine

## Acceptance criteria
A phase is acceptable only if:
1. Required contracts/specs for that phase exist.
2. Tests for changed behavior pass deterministically.
3. Lint/type checks pass.
4. No forbidden scope was introduced.
5. Release-gate criteria in `specs/runbooks/release-gates.md` are met.
