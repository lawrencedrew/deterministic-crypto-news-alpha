from __future__ import annotations

import hashlib
from typing import Any

from news_alpha.event_rules import (
    classify_event_type,
    evidence_snippets,
    extract_asset_symbols,
    normalize_text,
)
from news_alpha.models import (
    CandidateAssetImpact,
    CandidateStatus,
    EventCandidate,
    EventType,
    ImpactDirection,
    ParsedDocument,
)
from news_alpha.serialization import canonical_json_dumps


def _candidate_id(payload: dict[str, Any]) -> str:
    digest = hashlib.sha256(canonical_json_dumps(payload).encode("utf-8")).hexdigest()
    return f"evc_{digest[:24]}"


def _summary(parsed: ParsedDocument) -> str:
    headline = parsed.title.strip()
    if headline:
        return headline
    body = parsed.body_text.strip()
    return body.splitlines()[0][:200] if body else ""


def extract_event_candidate(parsed: ParsedDocument) -> EventCandidate:
    combined_text = f"{parsed.title}\n{parsed.body_text}".strip()
    event_type, rule_trace = classify_event_type(combined_text)
    asset_symbols = extract_asset_symbols(combined_text)

    if event_type is EventType.OTHER_UNKNOWN:
        status = CandidateStatus.ABSTAIN_INSUFFICIENT_INFORMATION
        confidence = 0.0
    else:
        status = CandidateStatus.CLASSIFIED
        confidence = 0.9 if asset_symbols else 0.7

    evidence_keywords = [
        item.split(":")[-1] for item in rule_trace if item.startswith("matched:")
    ]
    evidence_keywords.extend(asset_symbols)
    evidence = evidence_snippets(combined_text, evidence_keywords)

    impacts = [
        CandidateAssetImpact(
            asset_symbol=symbol,
            impact_direction=ImpactDirection.UNCERTAIN,
            confidence=0.6 if status is CandidateStatus.CLASSIFIED else 0.0,
            rationale="mention_extracted_from_text",
            provenance_refs=parsed.provenance_refs,
        )
        for symbol in asset_symbols
    ]

    serialized_impacts = [item.model_dump(mode="json", exclude_none=True) for item in impacts]
    canonical_payload = {
        "parsed_document_id": parsed.parsed_document_id,
        "event_type": event_type,
        "status": status,
        "summary": _summary(parsed),
        "evidence": evidence,
        "candidate_asset_impacts": serialized_impacts,
        "rule_trace": rule_trace,
    }

    return EventCandidate(
        event_candidate_id=_candidate_id(canonical_payload),
        parsed_document_id=parsed.parsed_document_id,
        event_type=event_type,
        extraction_status=status,
        event_time_estimate=None,
        summary=_summary(parsed),
        confidence=confidence,
        evidence=evidence,
        candidate_asset_impacts=impacts,
        rule_trace=rule_trace,
        processed_at=parsed.processed_at,
        provenance_refs=parsed.provenance_refs,
    )


def event_cluster_key(candidate: EventCandidate) -> str:
    if candidate.extraction_status is CandidateStatus.ABSTAIN_INSUFFICIENT_INFORMATION:
        return f"singleton:{candidate.event_candidate_id}"

    assets = sorted({impact.asset_symbol for impact in candidate.candidate_asset_impacts})
    if not assets:
        return f"singleton:{candidate.event_candidate_id}"

    summary_norm = normalize_text(candidate.summary)
    if len(summary_norm) < 20:
        return f"singleton:{candidate.event_candidate_id}"

    return f"{candidate.event_type}|{'/'.join(assets)}|{summary_norm[:80]}"
