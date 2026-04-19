# Runbook: Coding Workflow

## Objective
Provide a repeatable path from specs to code while preserving governance and research integrity.

## Stepwise workflow
1. Read relevant specs and runbooks.
2. Write a concise implementation audit:
   - assumptions, gaps, risks, blockers
3. Draft minimal file-level plan.
4. Implement one small increment.
5. Run targeted checks immediately.
6. Commit/report before next increment.

## Required checks per increment
- Unit/contract tests related to changed code
- Lint check for touched files
- Type check for touched modules (or full project when cheap)

## Blocker protocol
If a spec gap blocks safe implementation:
1. Stop coding that path.
2. Record blocker with exact missing contract.
3. Propose spec patch or ADR.
4. Resume only after resolution.

## Diff quality standards
- Keep changes focused, reversible, and reviewable.
- Avoid broad refactors during contract-establishment phases.
- Preserve deterministic behavior and explicit typing.

## Post-Phase-4 hardening
- Use `specs/runbooks/replay-hardening.md` for strict replay verification and golden drift policy.
