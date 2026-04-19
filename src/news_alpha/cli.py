from __future__ import annotations

import argparse
from datetime import UTC, datetime
from pathlib import Path

from news_alpha.event_pipeline import load_parsed_documents, run_event_pipeline
from news_alpha.fixture_adapter import DeterministicFixtureAdapter
from news_alpha.models import CredibilityTier, Source, SourceKind
from news_alpha.parser_dispatch import ParserDispatcher
from news_alpha.parsers import MetadataOnlyParser, PlainTextParser
from news_alpha.pipeline import run_backfill, run_ingest_once
from news_alpha.schema_export import export_all_schemas
from news_alpha.source_registry import SourceRegistry


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="news-alpha")
    sub = parser.add_subparsers(dest="command", required=True)

    backfill_help = "Run deterministic replay backfill from fixture JSON/JSONL"
    backfill = sub.add_parser("backfill", help=backfill_help)
    backfill.add_argument("--source-id", required=True)
    backfill.add_argument("--source-name", required=True)
    backfill.add_argument("--base-url", required=True)
    backfill.add_argument("--fixture-path", required=True)
    backfill.add_argument("--artifacts-dir", default="artifacts")
    backfill.add_argument("--limit", type=int, default=100)
    backfill.add_argument("--with-events", action="store_true")

    ingest_once = sub.add_parser("ingest-once", help="Run a single ingest pass from fixture")
    ingest_once.add_argument("--source-id", required=True)
    ingest_once.add_argument("--source-name", required=True)
    ingest_once.add_argument("--base-url", required=True)
    ingest_once.add_argument("--fixture-path", required=True)
    ingest_once.add_argument("--artifacts-dir", default="artifacts")
    ingest_once.add_argument("--with-events", action="store_true")

    eventize = sub.add_parser("eventize", help="Run deterministic ParsedDocument -> Event pipeline")
    eventize.add_argument("--artifacts-dir", default="artifacts")
    eventize.add_argument("--parsed-path", default="records/parsed_documents.jsonl")

    export = sub.add_parser("export-schemas", help="Export JSON schemas for canonical entities")
    export.add_argument("--out-dir", default="schemas")

    return parser


def _build_source(args: argparse.Namespace) -> Source:
    now = datetime.now(tz=UTC)
    source_id = str(args.source_id)
    source_name = str(args.source_name)
    base_url = str(args.base_url)
    return Source(
        source_id=source_id,
        name=source_name,
        kind=SourceKind.NEWS_SITE,
        base_url=base_url,
        credibility_tier=CredibilityTier.UNKNOWN,
        active=True,
        policy_tags=[],
        created_at=now,
        updated_at=now,
    )


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)

    if args.command == "export-schemas":
        written = export_all_schemas(Path(args.out_dir))
        print(f"exported {len(written)} schemas to {args.out_dir}")
        return 0

    if args.command == "eventize":
        artifacts_dir = Path(args.artifacts_dir)
        parsed_path = artifacts_dir / Path(args.parsed_path)
        parsed = load_parsed_documents(parsed_path)
        candidates, market_events = run_event_pipeline(parsed, artifacts_dir)
        status = "eventize completed: "
        status += f"candidates={len(candidates)} "
        status += f"market_events={len(market_events)}"
        print(status)
        return 0

    source = _build_source(args)
    registry = SourceRegistry(Path(args.artifacts_dir) / "registry" / "sources.json")
    registry.upsert(source)
    adapter = DeterministicFixtureAdapter(Path(args.fixture_path))
    dispatcher = ParserDispatcher(parsers=[PlainTextParser()], fallback_parser=MetadataOnlyParser())

    if args.command == "backfill":
        raws, parseds = run_backfill(
            source=source,
            adapter=adapter,
            parser=dispatcher,
            artifacts_dir=Path(args.artifacts_dir),
            limit=args.limit,
        )
        if args.with_events:
            run_event_pipeline(parseds, Path(args.artifacts_dir))
        print(f"backfill completed: raw={len(raws)} parsed={len(parseds)}")
        return 0

    if args.command == "ingest-once":
        raws, parseds = run_ingest_once(
            source=source,
            adapter=adapter,
            parser=dispatcher,
            artifacts_dir=Path(args.artifacts_dir),
        )
        if args.with_events:
            run_event_pipeline(parseds, Path(args.artifacts_dir))
        print(f"ingest-once completed: raw={len(raws)} parsed={len(parseds)}")
        return 0

    parser.error("unknown command")
    return 2
