from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path

from news_alpha.contracts import FetchedDocument, SourceAdapter
from news_alpha.models import CredibilityTier, Source, SourceKind
from news_alpha.parser_dispatch import ParserDispatcher
from news_alpha.parsers import MetadataOnlyParser, PlainTextParser
from news_alpha.pipeline import run_backfill, run_ingest_once


class MockAdapter(SourceAdapter):
    def __init__(self) -> None:
        self._docs = [
            FetchedDocument(
                source_document_id="doc1",
                canonical_url="https://example.com/doc1",
                content_type="text/plain",
                content_bytes=b"Breaking News\nBody",
                published_at=None,
                first_seen_at=datetime(2026, 1, 1, tzinfo=UTC),
                ingested_at=datetime(2026, 1, 1, tzinfo=UTC),
                metadata={"k": "v"},
            ),
            FetchedDocument(
                source_document_id="doc2",
                canonical_url="https://example.com/doc2",
                content_type="text/plain",
                content_bytes=b"Another News\nBody2",
                published_at=None,
                first_seen_at=datetime(2026, 1, 1, 0, 1, tzinfo=UTC),
                ingested_at=datetime(2026, 1, 1, 0, 1, tzinfo=UTC),
                metadata={"k": "v2"},
            ),
        ]

    def fetch_backfill(self, source: Source, limit: int) -> list[FetchedDocument]:
        del source
        return self._docs[:limit]

    def fetch_once(self, source: Source) -> list[FetchedDocument]:
        del source
        return self._docs[:1]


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


def test_run_backfill_and_ingest_once(tmp_path: Path) -> None:
    adapter = MockAdapter()
    dispatcher = ParserDispatcher(parsers=[PlainTextParser()], fallback_parser=MetadataOnlyParser())
    source = _source()

    raw_docs, parsed_docs = run_backfill(
        source=source,
        adapter=adapter,
        parser=dispatcher,
        artifacts_dir=tmp_path,
        limit=2,
    )

    assert len(raw_docs) == 2
    assert len(parsed_docs) == 2
    assert parsed_docs[0].provenance_refs[0].raw_document_id == raw_docs[0].raw_document_id

    raw_docs_once, parsed_docs_once = run_ingest_once(
        source=source,
        adapter=adapter,
        parser=dispatcher,
        artifacts_dir=tmp_path,
    )
    assert len(raw_docs_once) == 1
    assert len(parsed_docs_once) == 1
