# Evaluation Specification

## Goal
Assess whether event-linked hypotheses provide alpha relative to simple benchmarks under leakage-safe, replayable methodology.

## Methodology: event study
- Anchor observations to event timestamps with strict timestamp discipline.
- Evaluate multiple short horizons (example: 15m, 1h, 4h, 24h; exact set configurable).
- Compute directional and magnitude-aware metrics.

## Baseline comparisons (required)
At minimum compare against:
1. No-signal baseline (always abstain)
2. Directional naive baseline (e.g., constant prior)
3. Randomized coverage-matched baseline

Model/system outputs are invalid without baseline context.

## Leakage and hindsight constraints
- No feature/evidence generated after allowed decision cutoff.
- `published_at` unavailable cases must not assume earlier times.
- Selection must not condition on future returns.
- Revisions/late edits must preserve original first-seen evidence.

## Calibration and abstention
- Report confidence calibration, not only hit rate.
- Abstention is a required option and must be measured:
  - coverage
  - precision/quality conditional on non-abstain
  - utility relative to abstain baseline

## Reproducibility requirements
- Fixed evaluation configs with immutable hash IDs
- Deterministic replay over frozen datasets
- Versioned metric definitions
- Store all evaluation artifacts with provenance lineage
