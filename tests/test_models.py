from __future__ import annotations

from datetime import UTC, datetime, timedelta

import pytest
from pydantic import ValidationError

from news_alpha.models import (
    AssetImpact,
    CredibilityTier,
    Horizon,
    ImpactDirection,
    ParsedDocument,
    ProvenanceRef,
    RawDocument,
    SignalCandidate,
    SignalState,
    Source,
    SourceKind,
)


def _now() -> datetime:
    return datetime(2026, 1, 1, tzinfo=UTC)


def test_raw_document_time_order_enforced() -> None:
    first_seen = _now()
    with pytest.raises(ValidationError):
        RawDocument(
            raw_document_id="raw_1",
            source_id="src_1",
            source_document_id=None,
            canonical_url="https://example.com/doc",
            retrieval_method="adapter",
            content_type="text/plain",
            raw_content_path="/tmp/raw.bin",
            raw_content_sha256="a" * 64,
            published_at=None,
            first_seen_at=first_seen,
            ingested_at=first_seen - timedelta(seconds=1),
            metadata={},
        )


def test_asset_symbol_normalization_uppercase() -> None:
    impact = AssetImpact(
        asset_impact_id="ai_1",
        market_event_id="me_1",
        asset_symbol=" btc ",
        impact_direction=ImpactDirection.UP,
        confidence=0.7,
        rationale="test",
        provenance_refs=[ProvenanceRef(raw_document_id="raw_1", raw_content_sha256="b" * 64)],
        processed_at=_now(),
    )
    assert impact.asset_symbol == "BTC"


def test_signal_candidate_requires_abstain_enum_support() -> None:
    signal = SignalCandidate(
        signal_candidate_id="sc_1",
        market_event_id="me_1",
        asset_symbol="eth",
        horizon=Horizon.H1H,
        signal_state=SignalState.ABSTAIN,
        confidence=0.4,
        generated_at=_now(),
        provenance_refs=[ProvenanceRef(raw_document_id="raw_1", raw_content_sha256="c" * 64)],
    )
    assert signal.signal_state is SignalState.ABSTAIN


def test_source_model_valid() -> None:
    now = _now()
    source = Source(
        source_id="source_1",
        name="Example",
        kind=SourceKind.NEWS_SITE,
        base_url="https://example.com",
        credibility_tier=CredibilityTier.PRIMARY_MEDIA,
        active=True,
        policy_tags=["english"],
        created_at=now,
        updated_at=now,
    )
    assert source.kind is SourceKind.NEWS_SITE




def test_derived_models_require_provenance_refs() -> None:
    with pytest.raises(ValidationError):
        ParsedDocument(
            parsed_document_id="parsed_1",
            raw_document_id="raw_1",
            raw_content_sha256="d" * 64,
            parser_name="plaintext",
            parser_version="1.0.0",
            processed_at=_now(),
            title="headline",
            language="en",
            body_text="body",
            entities=[],
            parse_warnings=[],
            provenance_refs=[],
        )
def test_parsed_document_links_to_raw_provenance() -> None:
    parsed = ParsedDocument(
        parsed_document_id="parsed_1",
        raw_document_id="raw_1",
        raw_content_sha256="d" * 64,
        parser_name="plaintext",
        parser_version="1.0.0",
        processed_at=_now(),
        title="headline",
        language="en",
        body_text="body",
        entities=[],
        parse_warnings=[],
        provenance_refs=[ProvenanceRef(raw_document_id="raw_1", raw_content_sha256="d" * 64)],
    )
    assert parsed.provenance_refs[0].raw_document_id == parsed.raw_document_id
