from __future__ import annotations

import hashlib
from datetime import UTC, datetime
from pathlib import Path

from news_alpha.contracts import FetchedDocument, RawIngestionInterface
from news_alpha.models import RawDocument, Source
from news_alpha.serialization import append_jsonl


class FilesystemRawIngestion(RawIngestionInterface):
    def __init__(self, artifacts_dir: Path) -> None:
        self._artifacts_dir = artifacts_dir

    def ingest_fetched_document(self, source: Source, fetched: FetchedDocument) -> RawDocument:
        raw_sha = hashlib.sha256(fetched.content_bytes).hexdigest()
        raw_doc_id = f"raw_{raw_sha[:16]}"
        relative_content_path = Path("raw") / source.source_id / f"{raw_doc_id}.bin"
        content_path = self._artifacts_dir / relative_content_path
        content_path.parent.mkdir(parents=True, exist_ok=True)
        if not content_path.exists():
            content_path.write_bytes(fetched.content_bytes)

        ingested_at = fetched.ingested_at or fetched.first_seen_at or datetime.now(tz=UTC)
        metadata = dict(fetched.metadata)
        if fetched.title is not None:
            metadata["title"] = fetched.title

        raw_document = RawDocument(
            raw_document_id=raw_doc_id,
            source_id=source.source_id,
            source_document_id=fetched.source_document_id,
            canonical_url=fetched.canonical_url,
            retrieval_method="adapter",
            content_type=fetched.content_type,
            raw_content_path=relative_content_path.as_posix(),
            raw_content_sha256=raw_sha,
            published_at=fetched.published_at,
            first_seen_at=fetched.first_seen_at,
            ingested_at=ingested_at,
            metadata=metadata,
        )

        records_path = self._artifacts_dir / "records" / "raw_documents.jsonl"
        append_jsonl(records_path, [raw_document.model_dump(mode="json", exclude_none=True)])
        return raw_document
