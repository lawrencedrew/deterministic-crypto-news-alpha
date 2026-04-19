# Governance Specification

## Governance goals
- Prevent scope drift into live trading.
- Preserve scientific and operational integrity.
- Enforce deterministic, reviewable development.

## Repository rules
1. Specs precede implementation for new subsystems.
2. Architecture changes require spec update and possibly ADR.
3. Every PR must declare phase alignment.
4. No hidden assumptions: unresolved gaps are explicit blockers.

## Phase gates
- Work may only target one active phase objective per change set.
- Advancing phase requires all gate checks in release runbook.
- Out-of-phase work must be deferred to roadmap.

## Forbidden scope drift
Hard forbidden unless governance is amended:
- Any live execution or exchange integration
- Leverage/margin/portfolio allocation engines
- Undocumented model-driven auto-trading behavior

## Change control
- Normative rules in `specs/` are source of truth.
- Behavioral changes require corresponding spec diff.
- Major architectural decisions require ADR.

## Review and reporting expectations
Every substantial task report must include:
1. Scope completed
2. Files changed
3. Invariants preserved/enforced
4. Validation results (tests/lint/typecheck)
5. Blockers/open questions
6. Next-step recommendation
