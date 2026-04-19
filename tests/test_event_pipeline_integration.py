from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path

from news_alpha.event_pipeline import run_event_pipeline
from news_alpha.models import ParsedDocument, ProvenanceRef


def _parsed(parsed_id: str, raw_id: str, title: str, body: str) -> ParsedDocument:
    return ParsedDocument(
        parsed_document_id=parsed_id,
        raw_document_id=raw_id,
        raw_content_sha256="c" * 64,
        parser_name="plaintext",
        parser_version="1.0.0",
        processed_at=datetime(2026, 1, 1, tzinfo=UTC),
        title=title,
        language="en",
        body_text=body,
        entities=[],
        parse_warnings=[],
        provenance_refs=[ProvenanceRef(raw_document_id=raw_id, raw_content_sha256="c" * 64)],
    )


def test_event_pipeline_replay_outputs_are_byte_identical(tmp_path: Path) -> None:
    parsed_docs = [
        _parsed("p1", "r1", "SEC update", "SEC approves ETF for BTC"),
        _parsed("p2", "r2", "Exchange listing", "Exchange listing ETH"),
    ]

    run_event_pipeline(parsed_docs, tmp_path / "run1")
    run_event_pipeline(parsed_docs, tmp_path / "run2")

    evc1 = (tmp_path / "run1" / "records" / "event_candidates.jsonl").read_text(encoding="utf-8")
    evc2 = (tmp_path / "run2" / "records" / "event_candidates.jsonl").read_text(encoding="utf-8")
    mev1 = (tmp_path / "run1" / "records" / "market_events.jsonl").read_text(encoding="utf-8")
    mev2 = (tmp_path / "run2" / "records" / "market_events.jsonl").read_text(encoding="utf-8")

    assert evc1 == evc2
    assert mev1 == mev2
