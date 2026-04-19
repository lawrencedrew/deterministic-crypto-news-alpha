from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path

import pytest

from news_alpha.fixture_adapter import DeterministicFixtureAdapter
from news_alpha.models import CredibilityTier, Source, SourceKind
from news_alpha.parser_dispatch import ParserDispatcher
from news_alpha.parsers import MetadataOnlyParser, PlainTextParser
from news_alpha.pipeline import run_backfill


def _source() -> Source:
    now = datetime(2026, 1, 1, tzinfo=UTC)
    return Source(
        source_id="source_a",
        name="Source A",
        kind=SourceKind.NEWS_SITE,
        base_url="https://example.com",
        credibility_tier=CredibilityTier.PRIMARY_MEDIA,
        active=True,
        policy_tags=[],
        created_at=now,
        updated_at=now,
    )


def _write_jsonl(path: Path, rows: list[dict[str, object]]) -> None:
    path.write_text("\n".join(json.dumps(r) for r in rows) + "\n", encoding="utf-8")


def _dispatcher() -> ParserDispatcher:
    return ParserDispatcher(parsers=[PlainTextParser()], fallback_parser=MetadataOnlyParser())


def test_replay_first_seen_is_preserved(tmp_path: Path) -> None:
    fixture_path = tmp_path / "fixture.jsonl"
    _write_jsonl(
        fixture_path,
        [
            {
                "source_id": "source_a",
                "external_document_id": "doc-1",
                "content_type": "text/plain",
                "text_payload": "Hello world",
                "first_seen_at": "2026-01-01T00:00:00+00:00",
                "published_at": "2025-12-31T23:59:00+00:00",
                "url": "https://example.com/doc-1",
                "metadata": {"x": "1"},
            }
        ],
    )
    adapter = DeterministicFixtureAdapter(fixture_path)
    raw_docs, _ = run_backfill(_source(), adapter, _dispatcher(), tmp_path / "artifacts", limit=10)
    assert raw_docs[0].first_seen_at == datetime(2026, 1, 1, tzinfo=UTC)


def test_replay_missing_first_seen_fails_closed(tmp_path: Path) -> None:
    fixture_path = tmp_path / "fixture.jsonl"
    _write_jsonl(
        fixture_path,
        [
            {
                "source_id": "source_a",
                "external_document_id": "doc-1",
                "content_type": "text/plain",
                "text_payload": "Hello world",
            }
        ],
    )
    adapter = DeterministicFixtureAdapter(fixture_path)
    with pytest.raises(ValueError, match="first_seen_at"):
        run_backfill(_source(), adapter, _dispatcher(), tmp_path / "artifacts", limit=10)


def test_invalid_published_at_is_null_and_first_seen_unchanged(tmp_path: Path) -> None:
    fixture_path = tmp_path / "fixture.jsonl"
    _write_jsonl(
        fixture_path,
        [
            {
                "source_id": "source_a",
                "source_document_key": "doc-1",
                "content_type": "text/plain",
                "text_payload": "Hello world",
                "first_seen_at": "2026-01-01T00:00:00+00:00",
                "published_at": "not-a-timestamp",
            }
        ],
    )
    adapter = DeterministicFixtureAdapter(fixture_path)
    raw_docs, _ = run_backfill(_source(), adapter, _dispatcher(), tmp_path / "artifacts", limit=10)
    assert raw_docs[0].published_at is None
    assert raw_docs[0].first_seen_at == datetime(2026, 1, 1, tzinfo=UTC)


def test_non_text_payload_metadata_only_fallback(tmp_path: Path) -> None:
    fixture_path = tmp_path / "fixture.jsonl"
    _write_jsonl(
        fixture_path,
        [
            {
                "source_id": "source_a",
                "external_document_id": "doc-2",
                "content_type": "application/pdf",
                "raw_base64": "UERG",  # PDF
                "first_seen_at": "2026-01-01T00:00:00+00:00",
                "title": "PDF doc",
            }
        ],
    )
    adapter = DeterministicFixtureAdapter(fixture_path)
    _, parsed_docs = run_backfill(
        _source(),
        adapter,
        _dispatcher(),
        tmp_path / "artifacts",
        limit=10,
    )
    assert len(parsed_docs) == 1
    assert parsed_docs[0].parser_name == "metadata_only"
    assert parsed_docs[0].body_text == ""


def test_replay_outputs_are_byte_identical_across_runs(tmp_path: Path) -> None:
    fixture_path = tmp_path / "fixture.jsonl"
    _write_jsonl(
        fixture_path,
        [
            {
                "source_id": "source_a",
                "external_document_id": "doc-1",
                "content_type": "text/plain",
                "text_payload": "Alpha\nBody",
                "first_seen_at": "2026-01-01T00:00:00+00:00",
            },
            {
                "source_id": "source_a",
                "external_document_id": "doc-2",
                "content_type": "application/octet-stream",
                "raw_base64": "AQID",
                "first_seen_at": "2026-01-01T00:01:00+00:00",
            },
        ],
    )

    adapter = DeterministicFixtureAdapter(fixture_path)
    run_backfill(_source(), adapter, _dispatcher(), tmp_path / "run1", limit=10)
    run_backfill(_source(), adapter, _dispatcher(), tmp_path / "run2", limit=10)

    raw1 = (tmp_path / "run1" / "records" / "raw_documents.jsonl").read_text(encoding="utf-8")
    raw2 = (tmp_path / "run2" / "records" / "raw_documents.jsonl").read_text(encoding="utf-8")
    parsed1 = (tmp_path / "run1" / "records" / "parsed_documents.jsonl").read_text(encoding="utf-8")
    parsed2 = (tmp_path / "run2" / "records" / "parsed_documents.jsonl").read_text(encoding="utf-8")

    assert raw1 == raw2
    assert parsed1 == parsed2


def test_fixture_record_ordering_is_stable(tmp_path: Path) -> None:
    fixture_path = tmp_path / "fixture.jsonl"
    _write_jsonl(
        fixture_path,
        [
            {
                "source_id": "source_a",
                "external_document_id": "z-doc",
                "content_type": "text/plain",
                "text_payload": "Z",
                "first_seen_at": "2026-01-01T00:01:00+00:00",
            },
            {
                "source_id": "source_a",
                "external_document_id": "a-doc",
                "content_type": "text/plain",
                "text_payload": "A",
                "first_seen_at": "2026-01-01T00:00:00+00:00",
            },
        ],
    )
    adapter = DeterministicFixtureAdapter(fixture_path)
    raw_docs, _ = run_backfill(_source(), adapter, _dispatcher(), tmp_path / "artifacts", limit=10)
    assert [d.source_document_id for d in raw_docs] == ["a-doc", "z-doc"]
