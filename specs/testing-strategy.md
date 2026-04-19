# Testing Strategy Specification

## Testing goals
Guarantee deterministic, typed, reproducible behavior and prevent integrity regressions.

## Test pyramid
1. Unit tests
   - Field validators, timestamp ordering, deterministic transforms
2. Contract/schema tests
   - Pydantic and JSON-schema conformance for canonical entities
3. Integration tests (offline/mocked)
   - Ingestion->parse->artifact lineage within isolated environment
4. Golden tests
   - Stable expected outputs for fixed fixtures
5. Replay tests
   - Full deterministic rerun on frozen fixture datasets

## Determinism requirements
- Fixed seeds where randomness exists.
- Stable ordering in outputs.
- Deterministic serialization for hash-sensitive artifacts.

## Network policy for tests
- Required test suite must run without external network.
- Use mocks/fixtures for HTTP and source content.
- Network tests, if any, must be optional and excluded from CI required gates.

## CI gate expectations
Required gates for merge:
- `ruff` lint/format checks
- `mypy` type checks
- `pytest` deterministic required suite

Any flaky test is a release blocker.
