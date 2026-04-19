# Architecture Decision Records (ADRs)

## Purpose
ADRs capture durable architecture decisions with context, alternatives, and consequences so future work remains consistent and auditable.

## Naming convention
Use sequential, zero-padded IDs:
- `0001-short-title.md`
- `0002-short-title.md`

Recommended ADR template sections:
1. Status (proposed/accepted/superseded)
2. Context
3. Decision
4. Alternatives considered
5. Consequences
6. Rollout/migration plan

## When an ADR is required
Create an ADR for any non-trivial architecture decision, including:
- Canonical data model/invariant changes
- New persistence strategy or schema evolution approach
- Determinism/replay guarantees that alter behavior
- Evaluation methodology changes affecting comparability
- Any change that materially impacts governance constraints

If uncertain, prefer writing an ADR.
