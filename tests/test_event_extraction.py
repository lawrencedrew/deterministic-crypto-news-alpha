from __future__ import annotations

from datetime import UTC, datetime

from news_alpha.event_extraction import extract_event_candidate
from news_alpha.models import CandidateStatus, EventType, ParsedDocument, ProvenanceRef


def _parsed(title: str, body: str, raw_id: str = "raw_1") -> ParsedDocument:
    return ParsedDocument(
        parsed_document_id=f"parsed_{raw_id}",
        raw_document_id=raw_id,
        raw_content_sha256="a" * 64,
        parser_name="plaintext",
        parser_version="1.0.0",
        processed_at=datetime(2026, 1, 1, tzinfo=UTC),
        title=title,
        language="en",
        body_text=body,
        entities=[],
        parse_warnings=[],
        provenance_refs=[ProvenanceRef(raw_document_id=raw_id, raw_content_sha256="a" * 64)],
    )


def test_event_candidate_deterministic_for_same_input() -> None:
    parsed = _parsed("SEC action on Bitcoin ETF", "The SEC approved a Bitcoin ETF for BTC.")
    a = extract_event_candidate(parsed)
    b = extract_event_candidate(parsed)
    a_json = a.model_dump(mode="json", exclude_none=True)
    b_json = b.model_dump(mode="json", exclude_none=True)
    assert a_json == b_json
    assert a.event_type is EventType.REGULATORY_LEGAL
    assert a.extraction_status is CandidateStatus.CLASSIFIED


def test_event_candidate_abstain_when_insufficient_information() -> None:
    parsed = _parsed("Misc update", "Hello world with no relevant rule keywords.")
    candidate = extract_event_candidate(parsed)
    assert candidate.event_type is EventType.OTHER_UNKNOWN
    assert candidate.extraction_status is CandidateStatus.ABSTAIN_INSUFFICIENT_INFORMATION
    assert candidate.evidence[0] == "insufficient_information"


def test_asset_impact_extraction_is_deterministic() -> None:
    parsed = _parsed("Exchange listing", "New listing for ETH and BTC on an exchange listing event")
    candidate = extract_event_candidate(parsed)
    symbols = [impact.asset_symbol for impact in candidate.candidate_asset_impacts]
    assert symbols == sorted(symbols)
    assert symbols == ["BTC", "ETH"]
