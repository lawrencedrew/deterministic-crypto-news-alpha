# Contributing Guide

## Branch hygiene
- Use short-lived feature branches.
- Branch naming: `feat/<area>-<summary>`, `fix/<area>-<summary>`, `docs/<area>-<summary>`.
- Keep branch scope aligned to one phase gate objective.

## Commit expectations
- Prefer small commits with clear intent.
- Conventional style recommended:
  - `feat: ...`
  - `fix: ...`
  - `docs: ...`
  - `test: ...`
  - `refactor: ...`
- Commit messages must mention affected spec section when behavior changes.

## Testing requirements
- Run local deterministic checks before requesting review.
- No network-dependent tests for required test paths.
- Add/update unit and contract tests for changed behavior.
- If behavior cannot be fully tested yet, add explicit TODO plus rationale in spec/issue.

## Review standards
Reviews check for:
- compliance with scope and governance
- timestamp/provenance integrity
- deterministic behavior and reproducibility
- typed interfaces and schema compatibility
- clear rollback/reversibility

## Proposing spec changes
1. Open a PR modifying relevant files in `specs/`.
2. Explain motivation, alternatives, and migration impact.
3. Link affected tests/contracts.
4. Wait for governance approval before implementation diverges from accepted specs.

## ADR rule
Meaningful architecture changes require ADR updates under `docs/adr/` before or with implementation.
Examples requiring ADR:
- storage model changes
- event identity/clustering strategy changes
- timestamp semantics changes
- evaluation methodology changes
