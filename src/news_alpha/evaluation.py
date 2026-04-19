from __future__ import annotations

import json
import random
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from news_alpha.evaluation_models import (
    DecisionCutoffPolicy,
    EvaluationConfig,
    OutcomeRecord,
    OutcomeTrend,
)
from news_alpha.models import EvaluationRecord, EventCandidate, Horizon, RawDocument
from news_alpha.serialization import append_jsonl


@dataclass(frozen=True)
class ReplayInputs:
    candidates: list[EventCandidate]
    raw_docs: list[RawDocument]
    outcomes: list[OutcomeRecord]


def _load_jsonl(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        raise ValueError(f"required input missing: {path}")
    rows: list[dict[str, Any]] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            rows.append(json.loads(line))
    return rows


def _load_replay_inputs(config: EvaluationConfig) -> ReplayInputs:
    candidates_data = _load_jsonl(config.event_candidate_path)
    raw_data = _load_jsonl(config.raw_document_path)
    outcomes_data = _load_jsonl(config.outcome_path)

    candidates = [EventCandidate.model_validate(item) for item in candidates_data]
    candidates = sorted(candidates, key=lambda item: item.event_candidate_id)

    raw_docs = [RawDocument.model_validate(item) for item in raw_data]
    outcomes = [OutcomeRecord.model_validate(item) for item in outcomes_data]
    return ReplayInputs(candidates=candidates, raw_docs=raw_docs, outcomes=outcomes)


def _decision_cutoff(raw_doc: RawDocument, policy: DecisionCutoffPolicy) -> Any:
    if policy is DecisionCutoffPolicy.FIRST_SEEN_ONLY:
        return raw_doc.first_seen_at
    if raw_doc.published_at is not None:
        return raw_doc.published_at
    return raw_doc.first_seen_at


def _system_prediction(candidate: EventCandidate) -> OutcomeTrend | None:
    if candidate.extraction_status.value.startswith("abstain"):
        return None
    if not candidate.candidate_asset_impacts:
        return None
    direction = candidate.candidate_asset_impacts[0].impact_direction
    if direction.value == "up":
        return OutcomeTrend.UP
    if direction.value == "down":
        return OutcomeTrend.DOWN
    return None


def _outcome_by_key(
    outcomes: list[OutcomeRecord],
) -> dict[tuple[str, str, Any], OutcomeRecord]:
    ordered = sorted(
        outcomes,
        key=lambda item: (
            item.asset_symbol,
            item.horizon,
            item.decision_time,
            item.outcome_id,
        ),
    )
    return {(item.asset_symbol, item.horizon, item.decision_time): item for item in ordered}


def _accuracy(
    predictions: Sequence[OutcomeTrend | None],
    labels: Sequence[OutcomeTrend],
) -> float:
    valid = [
        (prediction, label)
        for prediction, label in zip(predictions, labels, strict=True)
        if prediction is not None
    ]
    if not valid:
        return 0.0
    hits = sum(1 for prediction, label in valid if prediction == label)
    return hits / len(valid)


def _coverage(predictions: list[OutcomeTrend | None]) -> float:
    if not predictions:
        return 0.0
    non_abstain = sum(1 for prediction in predictions if prediction is not None)
    return non_abstain / len(predictions)


def _random_baseline_predictions(
    system_predictions: list[OutcomeTrend | None],
    rng: random.Random,
) -> list[OutcomeTrend | None]:
    non_abstain_target = sum(1 for prediction in system_predictions if prediction is not None)
    random_indices = list(range(len(system_predictions)))
    rng.shuffle(random_indices)
    selected = set(random_indices[:non_abstain_target])

    random_preds: list[OutcomeTrend | None] = []
    for idx in range(len(system_predictions)):
        if idx in selected:
            random_preds.append(OutcomeTrend.UP if rng.random() < 0.5 else OutcomeTrend.DOWN)
        else:
            random_preds.append(None)
    return random_preds


def _compute_processed_at(
    candidates: list[EventCandidate],
    raw_docs: list[RawDocument],
    outcomes: list[OutcomeRecord],
) -> Any:
    if candidates:
        return max(item.processed_at for item in candidates)
    if raw_docs:
        return raw_docs[0].ingested_at
    if outcomes:
        return outcomes[0].decision_time
    raise ValueError("no candidates/raw_docs/outcomes available for evaluation")


def _build_horizon_record(
    *,
    horizon: str,
    config: EvaluationConfig,
    candidates: list[EventCandidate],
    raw_by_id: dict[str, RawDocument],
    outcome_key: dict[tuple[str, str, Any], OutcomeRecord],
    rng: random.Random,
    raw_docs: list[RawDocument],
    outcomes: list[OutcomeRecord],
) -> EvaluationRecord:
    labels: list[OutcomeTrend] = []
    system_predictions: list[OutcomeTrend | None] = []

    for candidate in candidates:
        if not candidate.candidate_asset_impacts:
            continue
        raw_id = candidate.provenance_refs[0].raw_document_id
        if raw_id not in raw_by_id:
            raise ValueError(
                f"missing raw provenance for candidate {candidate.event_candidate_id}"
            )
        raw_doc = raw_by_id[raw_id]
        cutoff = _decision_cutoff(raw_doc, config.decision_cutoff_policy)

        symbol = candidate.candidate_asset_impacts[0].asset_symbol
        key = (symbol, horizon, cutoff)
        if key not in outcome_key:
            continue
        outcome = outcome_key[key]

        if outcome.outcome_window_start <= cutoff:
            raise ValueError("outcome_window_start must be strictly after decision cutoff")

        labels.append(outcome.directional_label)
        system_predictions.append(_system_prediction(candidate))

    coverage = _coverage(system_predictions)
    abstention_rate = 1.0 - coverage if system_predictions else 1.0
    system_accuracy = _accuracy(system_predictions, labels)

    always_abstain_preds = [None for _ in system_predictions]
    constant_prior_preds = [config.baseline.constant_prior_direction for _ in system_predictions]
    random_preds = _random_baseline_predictions(system_predictions, rng)

    baseline_metrics: dict[str, float] = {}
    if config.baseline.include_always_abstain:
        baseline_metrics["always_abstain"] = _accuracy(always_abstain_preds, labels)
    if config.baseline.include_constant_prior:
        baseline_metrics["constant_prior"] = _accuracy(constant_prior_preds, labels)
    if config.baseline.include_coverage_random:
        baseline_metrics["coverage_random"] = _accuracy(random_preds, labels)

    metrics = {
        "coverage": coverage,
        "abstention_rate": abstention_rate,
        "accuracy": system_accuracy,
        "count": float(len(system_predictions)),
        "class_up": float(
            sum(1 for prediction in system_predictions if prediction is OutcomeTrend.UP)
        ),
        "class_down": float(
            sum(1 for prediction in system_predictions if prediction is OutcomeTrend.DOWN)
        ),
        "class_abstain": float(
            sum(1 for prediction in system_predictions if prediction is None)
        ),
    }

    cfg_hash = config.config_hash()
    horizon_enum = Horizon(horizon)
    processed_at = _compute_processed_at(candidates, raw_docs, outcomes)
    provenance = sorted(
        [item.provenance_refs[0] for item in candidates if item.provenance_refs],
        key=lambda ref: (ref.raw_document_id, ref.raw_content_sha256),
    )
    if not provenance:
        raise ValueError("evaluation requires candidate provenance refs")

    return EvaluationRecord(
        evaluation_record_id=f"{config.resolved_evaluation_id()}_{horizon}",
        subject_id=f"horizon:{horizon}",
        evaluation_config_hash=cfg_hash,
        horizon=horizon_enum,
        metrics=metrics,
        baseline_metrics=baseline_metrics,
        processed_at=processed_at,
        provenance_refs=[provenance[0]],
    )


def _write_evaluation_records(artifacts_dir: Path, records: list[EvaluationRecord]) -> None:
    out_path = artifacts_dir / "records" / "evaluation_records.jsonl"
    append_jsonl(out_path, [item.model_dump(mode="json", exclude_none=True) for item in records])


def run_evaluation(config: EvaluationConfig, artifacts_dir: Path) -> list[EvaluationRecord]:
    if config.baseline.allow_slice_learning:
        raise ValueError("slice_learning baselines are forbidden in Phase 4")

    replay_inputs = _load_replay_inputs(config)
    raw_by_id = {item.raw_document_id: item for item in replay_inputs.raw_docs}
    outcome_key = _outcome_by_key(replay_inputs.outcomes)
    rng = random.Random(config.baseline.random_seed)

    records = [
        _build_horizon_record(
            horizon=horizon,
            config=config,
            candidates=replay_inputs.candidates,
            raw_by_id=raw_by_id,
            outcome_key=outcome_key,
            rng=rng,
            raw_docs=replay_inputs.raw_docs,
            outcomes=replay_inputs.outcomes,
        )
        for horizon in sorted(config.horizons)
    ]

    records = sorted(records, key=lambda item: item.evaluation_record_id)
    _write_evaluation_records(artifacts_dir, records)
    return records
