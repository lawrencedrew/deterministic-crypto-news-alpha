# Agent Operating Rules

This file is normative for autonomous or assisted coding agents working in this repository.

## Mission boundary
Build a deterministic research engine for crypto-news alpha research. Do not build a trading bot.

## Required workflow
1. Read relevant specs before coding:
   - `specs/system.md`
   - `specs/governance.md`
   - domain specs tied to the task
2. Produce a short pre-implementation audit:
   - assumptions confirmed
   - ambiguities
   - contradictions
   - missing contracts
   - research-integrity risks
3. Propose minimal file-level plan and expected tests/checks.
4. Implement in small increments with clean diffs.
5. After each meaningful increment, run applicable checks.
6. Stop and report blockers rather than guessing.

## Mandatory quality gates per task
- Tests relevant to changed scope must pass.
- Lint must pass.
- Type checks must pass.
- No network-dependent tests in CI path.
- New behavior must include tests or a tracked TODO with rationale.

## Forbidden actions
- Adding live trading/execution code
- Adding leverage/margin logic
- Silent scope expansion beyond the active phase
- Rewriting timestamps in ways that violate research-integrity definitions
- Introducing undocumented architecture changes without ADR/spec update
- Merging large opaque diffs without intermediate validation

## Definition of done by phase
- Phase 0: Governance/spec docs complete, consistent, and actionable.
- Phase 1: Typed models/contracts, schema validation, CLI skeleton, lint/type/test gates.
- Phase 2+: Only when prior phase gates in `specs/runbooks/release-gates.md` are met.

## Required reporting format after each task
1. Scope completed
2. Files created/changed
3. Invariants enforced
4. Tests/checks run and results
5. Open issues/blockers
6. Recommended next prompt

## Diff discipline
- Prefer additive, narrow, reversible changes.
- Keep PRs/patches cohesive to one purpose.
- If a spec gap blocks coding, surface it explicitly and pause implementation.
