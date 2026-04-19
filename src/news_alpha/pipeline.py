from __future__ import annotations

from pathlib import Path

from news_alpha.contracts import ParserContract, SourceAdapter
from news_alpha.ingestion import FilesystemRawIngestion
from news_alpha.models import ParsedDocument, RawDocument, Source
from news_alpha.serialization import append_jsonl


def run_backfill(
    source: Source,
    adapter: SourceAdapter,
    parser: ParserContract,
    artifacts_dir: Path,
    limit: int,
) -> tuple[list[RawDocument], list[ParsedDocument]]:
    ingestion = FilesystemRawIngestion(artifacts_dir)
    fetched_docs = adapter.fetch_backfill(source, limit=limit)
    raws: list[RawDocument] = []
    parseds: list[ParsedDocument] = []

    for fetched in fetched_docs:
        raw = ingestion.ingest_fetched_document(source, fetched)
        raws.append(raw)
        parseds.append(parser.parse(raw, artifacts_dir))

    parsed_path = artifacts_dir / "records" / "parsed_documents.jsonl"
    append_jsonl(
        parsed_path,
        [item.model_dump(mode="json", exclude_none=True) for item in parseds],
    )
    return raws, parseds


def run_ingest_once(
    source: Source,
    adapter: SourceAdapter,
    parser: ParserContract,
    artifacts_dir: Path,
) -> tuple[list[RawDocument], list[ParsedDocument]]:
    ingestion = FilesystemRawIngestion(artifacts_dir)
    fetched_docs = adapter.fetch_once(source)
    raws: list[RawDocument] = []
    parseds: list[ParsedDocument] = []

    for fetched in fetched_docs:
        raw = ingestion.ingest_fetched_document(source, fetched)
        raws.append(raw)
        parseds.append(parser.parse(raw, artifacts_dir))

    parsed_path = artifacts_dir / "records" / "parsed_documents.jsonl"
    append_jsonl(
        parsed_path,
        [item.model_dump(mode="json", exclude_none=True) for item in parseds],
    )
    return raws, parseds
