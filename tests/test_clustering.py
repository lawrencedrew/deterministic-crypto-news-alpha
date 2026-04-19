from __future__ import annotations

from datetime import UTC, datetime

from news_alpha.clustering import cluster_event_candidates
from news_alpha.models import (
    CandidateAssetImpact,
    CandidateStatus,
    EventCandidate,
    EventType,
    ImpactDirection,
    ProvenanceRef,
)


def _candidate(
    candidate_id: str,
    parsed_id: str,
    event_type: EventType,
    summary: str,
    symbols: list[str],
    abstain: bool = False,
) -> EventCandidate:
    refs = [ProvenanceRef(raw_document_id=f"raw_{parsed_id}", raw_content_sha256="b" * 64)]
    impacts = [
        CandidateAssetImpact(
            asset_symbol=s,
            impact_direction=ImpactDirection.UNCERTAIN,
            confidence=0.6,
            rationale="rule",
            provenance_refs=refs,
        )
        for s in symbols
    ]
    return EventCandidate(
        event_candidate_id=candidate_id,
        parsed_document_id=parsed_id,
        event_type=event_type,
        extraction_status=(
            CandidateStatus.ABSTAIN_INSUFFICIENT_INFORMATION
            if abstain
            else CandidateStatus.CLASSIFIED
        ),
        event_time_estimate=None,
        summary=summary,
        confidence=0.0 if abstain else 0.8,
        evidence=["evidence"],
        candidate_asset_impacts=impacts,
        rule_trace=["rule"],
        processed_at=datetime(2026, 1, 1, tzinfo=UTC),
        provenance_refs=refs,
    )


def test_singleton_clustering_works() -> None:
    c1 = _candidate("evc_1", "p1", EventType.OTHER_UNKNOWN, "short", [], abstain=True)
    clustered = cluster_event_candidates([c1])
    assert len(clustered) == 1
    assert clustered[0].cluster_members == ["evc_1"]


def test_duplicate_stories_cluster_without_provenance_loss() -> None:
    summary = "SEC approves bitcoin ETF event"
    c1 = _candidate("evc_a", "p1", EventType.REGULATORY_LEGAL, summary, ["BTC"])
    c2 = _candidate("evc_b", "p2", EventType.REGULATORY_LEGAL, summary, ["BTC"])
    clustered = cluster_event_candidates([c2, c1])
    assert len(clustered) == 1
    assert clustered[0].cluster_members == ["evc_a", "evc_b"]
    assert len(clustered[0].provenance_refs) == 2


def test_ambiguous_near_duplicates_remain_separate() -> None:
    c1 = _candidate("evc_a", "p1", EventType.REGULATORY_LEGAL, "SEC approves bitcoin ETF", ["BTC"])
    c2 = _candidate("evc_b", "p2", EventType.REGULATORY_LEGAL, "SEC updates policy", ["BTC"])
    clustered = cluster_event_candidates([c1, c2])
    assert len(clustered) == 2


def test_cluster_ids_and_member_order_stable() -> None:
    summary = "Exchange listing ETH"
    c1 = _candidate("evc_2", "p2", EventType.EXCHANGE_MARKET_STRUCTURE, summary, ["ETH"])
    c2 = _candidate("evc_1", "p1", EventType.EXCHANGE_MARKET_STRUCTURE, summary, ["ETH"])
    a = cluster_event_candidates([c1, c2])
    b = cluster_event_candidates([c2, c1])
    assert a[0].market_event_id == b[0].market_event_id
    assert a[0].cluster_members == ["evc_1", "evc_2"]
