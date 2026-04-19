# Runbook: Research Integrity

## Purpose
Protect temporal and provenance integrity so evaluation reflects realistic information availability.

## Timing integrity rules
The following timestamps are distinct and required:
- `published_at`: source-declared publication timestamp
- `first_seen_at`: first verifiable observation by our system
- `ingested_at`: persistence time into immutable raw store
- `processed_at`: downstream transformation completion time

Rules:
1. Never overwrite earlier timestamp fields with inferred values.
2. Preserve original raw evidence even if source later edits/deletes content.
3. Enforce ordering constraints where semantically required.

## First-seen vs published risks
- `published_at` may be missing, wrong, or revised.
- Use `first_seen_at` as system-observation anchor when publisher timing is uncertain.
- Never backdate first_seen using hindsight.

## Deduplication and clustering risks
- Premature dedup can erase provenance diversity.
- Keep all raw duplicates; cluster later at event layer.
- Cluster operations must maintain member-level lineage.

## Leakage and hindsight risks
- Do not use post-cutoff artifacts for pre-cutoff decisions.
- Preserve versioned parser outputs and configuration hashes.
- Keep evaluation datasets frozen and replayable.

## Reproducibility requirements
- Deterministic transforms
- Versioned contracts and parser versions
- Immutable links from derived outputs to raw content hashes
