from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any, Protocol

from news_alpha.models import ParsedDocument, RawDocument, Source


@dataclass(frozen=True, slots=True)
class FetchedDocument:
    source_document_id: str | None
    canonical_url: str
    content_type: str
    content_bytes: bytes
    published_at: datetime | None
    first_seen_at: datetime
    ingested_at: datetime | None = None
    title: str | None = None
    metadata: dict[str, Any] = field(default_factory=dict)


class SourceAdapter(Protocol):
    def fetch_backfill(self, source: Source, limit: int) -> list[FetchedDocument]:
        """Fetch historical/replay documents for a source."""

    def fetch_once(self, source: Source) -> list[FetchedDocument]:
        """Fetch latest available documents for a source."""


class RawIngestionInterface(Protocol):
    def ingest_fetched_document(self, source: Source, fetched: FetchedDocument) -> RawDocument:
        """Persist immutable raw content and return the created RawDocument."""


class ParserContract(Protocol):
    parser_name: str
    parser_version: str

    def supports(self, raw_document: RawDocument) -> bool:
        """Return whether this parser can parse the raw content type/document kind."""

    def parse(self, raw_document: RawDocument, artifacts_dir: Path) -> ParsedDocument:
        """Return deterministic parsed output linked to immutable raw provenance."""
