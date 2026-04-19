# Runbook: Deterministic Evaluation Replay

Scope
- Phase 4 deterministic evaluation/replay only.
- No trading, execution, portfolio logic, or adaptive optimization.

EvaluationConfig contract
Required fields:
- evaluation_id (optional; otherwise derived from config hash)
- horizons
- decision_cutoff_policy
- event_candidate_path
- market_event_path
- raw_document_path
- outcome_path
- baseline config
- random_seed via baseline config
- serialization_version
- evaluator_version
- fail-closed policies

Config hash
- Deterministic canonical JSON hash of EvaluationConfig.
- Must be present on every EvaluationRecord.

Leakage guards (fail-closed)
1. Missing required inputs -> error.
2. Missing timing fields -> error.
3. outcome_window_start <= decision_cutoff -> error.
4. Slice-learning baselines are forbidden in this phase.
5. Baseline parameters must be ex-ante config values only.

Baselines (Phase 4)
- always_abstain
- constant_prior (direction fixed by config)
- coverage_matched_random (fixed config seed, deterministic sampling)

Determinism requirements
- stable input ordering
- no wall-clock dependence in replay scoring
- canonical JSONL output
- same config + same inputs => byte-identical EvaluationRecord outputs
