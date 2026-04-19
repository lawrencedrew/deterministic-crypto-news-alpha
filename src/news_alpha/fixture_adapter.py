from __future__ import annotations

import base64
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, model_validator

from news_alpha.contracts import FetchedDocument, SourceAdapter
from news_alpha.models import Source


class FixtureRecord(BaseModel):
    model_config = ConfigDict(extra="forbid")

    source_id: str
    external_document_id: str | None = None
    source_document_key: str | None = None
    content_type: str
    text_payload: str | None = None
    raw_base64: str | None = None
    first_seen_at: datetime | None = None
    published_at: str | datetime | None = None
    url: str | None = None
    title: str | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)

    @model_validator(mode="after")
    def _validate_payload(self) -> FixtureRecord:
        if self.text_payload is None and self.raw_base64 is None:
            raise ValueError("Either text_payload or raw_base64 is required")
        return self

    def document_key(self) -> str | None:
        return self.external_document_id or self.source_document_key


def _parse_timestamp(value: datetime | str | None) -> datetime | None:
    if value is None:
        return None
    parsed = value if isinstance(value, datetime) else datetime.fromisoformat(value)
    if parsed.tzinfo is None:
        raise ValueError("timestamps must be timezone-aware")
    return parsed.astimezone(UTC)


class DeterministicFixtureAdapter(SourceAdapter):
    """Reads JSON/JSONL fixtures with stable ordering and replay-safe timestamp handling."""

    def __init__(self, fixture_path: Path) -> None:
        self._fixture_path = fixture_path

    def _load_records(self) -> list[FixtureRecord]:
        raw = self._fixture_path.read_text(encoding="utf-8")
        suffix = self._fixture_path.suffix.lower()
        payload: list[dict[str, Any]]
        if suffix == ".jsonl":
            payload = [json.loads(line) for line in raw.splitlines() if line.strip()]
        elif suffix == ".json":
            loaded = json.loads(raw)
            if isinstance(loaded, dict):
                records = loaded.get("records")
                if not isinstance(records, list):
                    raise ValueError("JSON fixture object must include a list field 'records'")
                payload = [dict(item) for item in records]
            elif isinstance(loaded, list):
                payload = [dict(item) for item in loaded]
            else:
                raise ValueError("JSON fixture must be list or object with 'records'")
        else:
            raise ValueError("Fixture must be .json or .jsonl")

        records = [FixtureRecord.model_validate(item) for item in payload]
        return sorted(
            records,
            key=lambda rec: (
                rec.first_seen_at.isoformat() if rec.first_seen_at else "",
                rec.document_key() or "",
                rec.url or "",
            ),
        )

    def _to_fetched(
        self,
        source: Source,
        record: FixtureRecord,
        replay_mode: bool,
    ) -> FetchedDocument:
        if record.source_id != source.source_id:
            raise ValueError(
                f"fixture source_id mismatch: expected {source.source_id}, got {record.source_id}"
            )

        if replay_mode and record.first_seen_at is None:
            raise ValueError("first_seen_at is required in replay/backfill mode")

        now = datetime.now(tz=UTC)
        first_seen = _parse_timestamp(record.first_seen_at) if record.first_seen_at else now
        assert first_seen is not None

        published: datetime | None = None
        try:
            published = _parse_timestamp(record.published_at)
        except Exception:  # noqa: BLE001
            published = None

        if record.text_payload is not None:
            payload = record.text_payload.encode("utf-8")
        else:
            assert record.raw_base64 is not None
            payload = base64.b64decode(record.raw_base64)

        doc_key = record.document_key()
        canonical_url = record.url or f"fixture://{source.source_id}/{doc_key or 'document'}"

        metadata: dict[str, Any] = dict(record.metadata)
        if record.title is not None:
            metadata["title"] = record.title

        return FetchedDocument(
            source_document_id=doc_key,
            canonical_url=canonical_url,
            content_type=record.content_type,
            content_bytes=payload,
            published_at=published,
            first_seen_at=first_seen,
            ingested_at=first_seen if replay_mode else None,
            title=record.title,
            metadata=metadata,
        )

    def fetch_backfill(self, source: Source, limit: int) -> list[FetchedDocument]:
        records = self._load_records()[:limit]
        return [self._to_fetched(source, record, replay_mode=True) for record in records]

    def fetch_once(self, source: Source) -> list[FetchedDocument]:
        records = self._load_records()
        if not records:
            return []
        return [self._to_fetched(source, records[0], replay_mode=False)]
