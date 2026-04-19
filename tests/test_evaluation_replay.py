from __future__ import annotations

from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

from news_alpha.evaluation import run_evaluation
from news_alpha.evaluation_models import (
    BaselineConfig,
    DecisionCutoffPolicy,
    EvaluationConfig,
    OutcomeRecord,
    OutcomeTrend,
)
from news_alpha.models import (
    CandidateAssetImpact,
    CandidateStatus,
    EventCandidate,
    EventStatus,
    EventType,
    ImpactDirection,
    MarketEvent,
    ProvenanceRef,
    RawDocument,
)
from news_alpha.serialization import append_jsonl


def _write_jsonl(path: Path, rows: list[dict[str, object]]) -> None:
    append_jsonl(path, rows)


def _raw(raw_id: str, first_seen: datetime, published: datetime | None) -> RawDocument:
    return RawDocument(
        raw_document_id=raw_id,
        source_id="s1",
        source_document_id=raw_id,
        canonical_url=f"https://example.com/{raw_id}",
        retrieval_method="fixture",
        content_type="text/plain",
        raw_content_path=f"raw/s1/{raw_id}.bin",
        raw_content_sha256="a" * 64,
        published_at=published,
        first_seen_at=first_seen,
        ingested_at=first_seen,
        metadata={},
    )


def _candidate(
    candidate_id: str,
    raw_id: str,
    processed_at: datetime,
    abstain: bool = False,
) -> EventCandidate:
    refs = [ProvenanceRef(raw_document_id=raw_id, raw_content_sha256="a" * 64)]
    impacts = [] if abstain else [
        CandidateAssetImpact(
            asset_symbol="BTC",
            impact_direction=ImpactDirection.UP,
            confidence=0.7,
            rationale="rule",
            provenance_refs=refs,
        )
    ]
    return EventCandidate(
        event_candidate_id=candidate_id,
        parsed_document_id=f"p_{candidate_id}",
        event_type=EventType.REGULATORY_LEGAL,
        extraction_status=(
            CandidateStatus.ABSTAIN_INSUFFICIENT_INFORMATION
            if abstain
            else CandidateStatus.CLASSIFIED
        ),
        event_time_estimate=None,
        summary="SEC approves BTC ETF",
        confidence=0.0 if abstain else 0.8,
        evidence=["SEC approves BTC ETF"],
        candidate_asset_impacts=impacts,
        rule_trace=["matched:regulatory_legal:sec"],
        processed_at=processed_at,
        provenance_refs=refs,
    )


def _market_event(
    event_id: str,
    member_ids: list[str],
    processed_at: datetime,
    raw_id: str,
) -> MarketEvent:
    refs = [ProvenanceRef(raw_document_id=raw_id, raw_content_sha256="a" * 64)]
    return MarketEvent(
        market_event_id=event_id,
        event_type=EventType.REGULATORY_LEGAL,
        cluster_key="regulatory_legal|BTC|sec approves btc etf",
        cluster_members=member_ids,
        canonical_event_time=None,
        status=EventStatus.OPEN,
        processed_at=processed_at,
        provenance_refs=refs,
    )


def _outcome(decision_time: datetime, horizon: str, label: OutcomeTrend) -> OutcomeRecord:
    return OutcomeRecord(
        outcome_id=f"out_{horizon}_{decision_time.isoformat()}",
        asset_symbol="BTC",
        horizon=horizon,
        decision_time=decision_time,
        outcome_window_start=decision_time + timedelta(minutes=5),
        outcome_window_end=decision_time + timedelta(minutes=10),
        realized_return=0.02,
        directional_label=label,
        provenance={"source": "frozen"},
    )


def _config(base: Path) -> EvaluationConfig:
    return EvaluationConfig(
        evaluation_id=None,
        horizons=["5m"],
        decision_cutoff_policy=DecisionCutoffPolicy.PUBLISHED_IF_AVAILABLE_ELSE_FIRST_SEEN,
        event_candidate_path=base / "records" / "event_candidates.jsonl",
        market_event_path=base / "records" / "market_events.jsonl",
        raw_document_path=base / "records" / "raw_documents.jsonl",
        outcome_path=base / "records" / "outcomes.jsonl",
        baseline=BaselineConfig(
            include_always_abstain=True,
            include_constant_prior=True,
            constant_prior_direction=OutcomeTrend.UP,
            include_coverage_random=True,
            random_seed=7,
            allow_slice_learning=False,
        ),
        serialization_version="v1",
        evaluator_version="v1",
        fail_on_unknown_fields=True,
        allow_published_time_for_cutoff=True,
    )


def test_replay_is_deterministic_and_byte_identical(tmp_path: Path) -> None:
    base1 = tmp_path / "run1"
    base2 = tmp_path / "run2"
    for base in [base1, base2]:
        raw_row = _raw(
            "raw1",
            datetime(2026, 1, 1, tzinfo=UTC),
            datetime(2026, 1, 1, tzinfo=UTC),
        ).model_dump(mode="json", exclude_none=True)
        _write_jsonl(base / "records" / "raw_documents.jsonl", [raw_row])

        candidate_row = _candidate(
            "evc1",
            "raw1",
            datetime(2026, 1, 1, tzinfo=UTC),
        ).model_dump(mode="json", exclude_none=True)
        _write_jsonl(base / "records" / "event_candidates.jsonl", [candidate_row])

        market_row = _market_event(
            "mev1",
            ["evc1"],
            datetime(2026, 1, 1, tzinfo=UTC),
            "raw1",
        ).model_dump(mode="json", exclude_none=True)
        _write_jsonl(base / "records" / "market_events.jsonl", [market_row])

        outcome_row = _outcome(
            datetime(2026, 1, 1, tzinfo=UTC),
            "5m",
            OutcomeTrend.UP,
        ).model_dump(mode="json", exclude_none=True)
        _write_jsonl(base / "records" / "outcomes.jsonl", [outcome_row])

    run_evaluation(_config(base1), base1)
    run_evaluation(_config(base2), base2)

    t1 = (base1 / "records" / "evaluation_records.jsonl").read_text(encoding="utf-8")
    t2 = (base2 / "records" / "evaluation_records.jsonl").read_text(encoding="utf-8")
    assert t1 == t2


def test_always_abstain_and_constant_prior_and_random_present(tmp_path: Path) -> None:
    base = tmp_path
    raw_row = _raw("raw1", datetime(2026, 1, 1, tzinfo=UTC), None).model_dump(
        mode="json",
        exclude_none=True,
    )
    _write_jsonl(base / "records" / "raw_documents.jsonl", [raw_row])

    candidate_row = _candidate(
        "evc1",
        "raw1",
        datetime(2026, 1, 1, tzinfo=UTC),
    ).model_dump(mode="json", exclude_none=True)
    _write_jsonl(base / "records" / "event_candidates.jsonl", [candidate_row])

    market_row = _market_event(
        "mev1",
        ["evc1"],
        datetime(2026, 1, 1, tzinfo=UTC),
        "raw1",
    ).model_dump(mode="json", exclude_none=True)
    _write_jsonl(base / "records" / "market_events.jsonl", [market_row])

    outcome_row = _outcome(datetime(2026, 1, 1, tzinfo=UTC), "5m", OutcomeTrend.UP).model_dump(
        mode="json",
        exclude_none=True,
    )
    _write_jsonl(base / "records" / "outcomes.jsonl", [outcome_row])

    records = run_evaluation(_config(base), base)
    rec = records[0]
    assert "always_abstain" in rec.baseline_metrics
    assert "constant_prior" in rec.baseline_metrics
    assert "coverage_random" in rec.baseline_metrics


def test_random_baseline_deterministic_with_fixed_seed(tmp_path: Path) -> None:
    base = tmp_path
    raw_row = _raw("raw1", datetime(2026, 1, 1, tzinfo=UTC), None).model_dump(
        mode="json",
        exclude_none=True,
    )
    _write_jsonl(base / "records" / "raw_documents.jsonl", [raw_row])

    candidate_row = _candidate(
        "evc1",
        "raw1",
        datetime(2026, 1, 1, tzinfo=UTC),
    ).model_dump(mode="json", exclude_none=True)
    _write_jsonl(base / "records" / "event_candidates.jsonl", [candidate_row])

    market_row = _market_event(
        "mev1",
        ["evc1"],
        datetime(2026, 1, 1, tzinfo=UTC),
        "raw1",
    ).model_dump(mode="json", exclude_none=True)
    _write_jsonl(base / "records" / "market_events.jsonl", [market_row])

    outcome_row = _outcome(datetime(2026, 1, 1, tzinfo=UTC), "5m", OutcomeTrend.UP).model_dump(
        mode="json",
        exclude_none=True,
    )
    _write_jsonl(base / "records" / "outcomes.jsonl", [outcome_row])

    cfg = _config(base)
    r1 = run_evaluation(cfg, base)
    r2 = run_evaluation(cfg, base)
    assert r1[0].baseline_metrics["coverage_random"] == r2[0].baseline_metrics["coverage_random"]


def test_leakage_guard_fails_closed_on_invalid_outcome_window(tmp_path: Path) -> None:
    base = tmp_path
    decision_time = datetime(2026, 1, 1, tzinfo=UTC)

    raw_row = _raw("raw1", decision_time, decision_time).model_dump(
        mode="json",
        exclude_none=True,
    )
    _write_jsonl(base / "records" / "raw_documents.jsonl", [raw_row])

    candidate_row = _candidate("evc1", "raw1", decision_time).model_dump(
        mode="json",
        exclude_none=True,
    )
    _write_jsonl(base / "records" / "event_candidates.jsonl", [candidate_row])

    market_row = _market_event("mev1", ["evc1"], decision_time, "raw1").model_dump(
        mode="json",
        exclude_none=True,
    )
    _write_jsonl(base / "records" / "market_events.jsonl", [market_row])

    bad = OutcomeRecord(
        outcome_id="bad",
        asset_symbol="BTC",
        horizon="5m",
        decision_time=decision_time,
        outcome_window_start=decision_time - timedelta(minutes=1),
        outcome_window_end=decision_time + timedelta(minutes=2),
        realized_return=0.01,
        directional_label=OutcomeTrend.UP,
        provenance={"source": "frozen"},
    )
    bad_row = bad.model_dump(mode="json", exclude_none=True)
    _write_jsonl(base / "records" / "outcomes.jsonl", [bad_row])

    with pytest.raises(ValueError, match="outcome_window_start"):
        run_evaluation(_config(base), base)


def test_disallow_slice_learning_guard(tmp_path: Path) -> None:
    base = tmp_path
    cfg = _config(base)
    cfg.baseline.allow_slice_learning = True
    with pytest.raises(ValueError, match="slice_learning"):
        run_evaluation(cfg, base)
