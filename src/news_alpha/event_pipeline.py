from __future__ import annotations

import json
from pathlib import Path

from news_alpha.clustering import cluster_event_candidates
from news_alpha.event_extraction import extract_event_candidate
from news_alpha.models import EventCandidate, MarketEvent, ParsedDocument
from news_alpha.serialization import append_jsonl


def build_event_candidates(parsed_documents: list[ParsedDocument]) -> list[EventCandidate]:
    candidates = [extract_event_candidate(parsed) for parsed in parsed_documents]
    return sorted(candidates, key=lambda item: item.event_candidate_id)


def run_event_pipeline(
    parsed_documents: list[ParsedDocument],
    artifacts_dir: Path,
) -> tuple[list[EventCandidate], list[MarketEvent]]:
    candidates = build_event_candidates(parsed_documents)
    market_events = cluster_event_candidates(candidates)

    records_dir = artifacts_dir / "records"
    append_jsonl(
        records_dir / "event_candidates.jsonl",
        [item.model_dump(mode="json", exclude_none=True) for item in candidates],
    )
    append_jsonl(
        records_dir / "market_events.jsonl",
        [item.model_dump(mode="json", exclude_none=True) for item in market_events],
    )

    return candidates, market_events


def load_parsed_documents(parsed_jsonl_path: Path) -> list[ParsedDocument]:
    if not parsed_jsonl_path.exists():
        return []
    text = parsed_jsonl_path.read_text(encoding="utf-8")
    lines = [line for line in text.splitlines() if line.strip()]
    parsed = [ParsedDocument.model_validate(json.loads(line)) for line in lines]
    return sorted(parsed, key=lambda item: item.parsed_document_id)
