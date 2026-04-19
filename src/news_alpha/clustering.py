from __future__ import annotations

import hashlib
from collections import defaultdict

from news_alpha.event_extraction import event_cluster_key
from news_alpha.models import EventCandidate, EventStatus, MarketEvent, ProvenanceRef
from news_alpha.serialization import canonical_json_dumps


def cluster_event_candidates(candidates: list[EventCandidate]) -> list[MarketEvent]:
    grouped: dict[str, list[EventCandidate]] = defaultdict(list)
    for candidate in sorted(candidates, key=lambda item: item.event_candidate_id):
        grouped[event_cluster_key(candidate)].append(candidate)

    market_events: list[MarketEvent] = []
    for cluster_key in sorted(grouped):
        members = sorted(grouped[cluster_key], key=lambda item: item.event_candidate_id)
        member_ids = [member.event_candidate_id for member in members]

        canonical_id_payload = {
            "cluster_key": cluster_key,
            "member_ids": member_ids,
        }
        canonical = canonical_json_dumps(canonical_id_payload)
        digest = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
        market_event_id = f"mev_{digest[:24]}"

        provenance_pairs = sorted(
            {
                (ref.raw_document_id, ref.raw_content_sha256)
                for member in members
                for ref in member.provenance_refs
            }
        )
        provenance_refs = [
            ProvenanceRef(raw_document_id=doc_id, raw_content_sha256=sha)
            for doc_id, sha in provenance_pairs
        ]

        event_time_estimates = [
            member.event_time_estimate for member in members if member.event_time_estimate
        ]
        canonical_event_time = min(event_time_estimates) if event_time_estimates else None
        processed_at = max(member.processed_at for member in members)

        market_events.append(
            MarketEvent(
                market_event_id=market_event_id,
                event_type=members[0].event_type,
                cluster_key=cluster_key,
                cluster_members=member_ids,
                canonical_event_time=canonical_event_time,
                status=EventStatus.OPEN,
                processed_at=processed_at,
                provenance_refs=provenance_refs,
            )
        )

    return sorted(market_events, key=lambda item: item.market_event_id)
