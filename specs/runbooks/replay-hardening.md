# Runbook: Replay Hardening and Golden Drift Control

Scope
- Post-Phase-4 hardening only.
- No feature expansion, no new research logic, no trading/execution.

Goals
1. Lock replay determinism.
2. Detect contract drift early.
3. Keep artifact compatibility explicit and reviewable.

Golden fixtures
- Canonical golden artifacts are in:
  - tests/fixtures/golden/records/event_candidates.jsonl
  - tests/fixtures/golden/records/market_events.jsonl
  - tests/fixtures/golden/records/evaluation_records.jsonl
- Golden inputs are frozen in:
  - tests/fixtures/frozen_replay/input/

Fixture philosophy
- Golden fixtures must represent deterministic output from frozen inputs.
- Tests compare byte content exactly.
- Fixture updates are allowed only when:
  1) intended contract/serialization behavior changes, and
  2) specs/runbooks are updated with rationale in the same change.

Regeneration rule
- Golden fixtures are not regenerated during normal test runs.
- Manual regeneration command:
  - PYTHONPATH=src .venv/bin/python scripts/regenerate_golden_fixtures.py

Strict replay verification command
- Single command for local/CI hardening checks:
  - PYTHONPATH=src .venv/bin/python scripts/strict_replay_verify.py

What strict verification enforces
1. ruff passes
2. mypy passes
3. pytest passes
4. schema export runs
5. generated schemas byte-match committed schemas
6. frozen replay run #1 and #2 byte-match for:
   - event_candidates.jsonl
   - market_events.jsonl
   - evaluation_records.jsonl

Failure policy
- Any drift or mismatch is a hard failure (non-zero exit).
- Do not update golden/schema artifacts silently.
