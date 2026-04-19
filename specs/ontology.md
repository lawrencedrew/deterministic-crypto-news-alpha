# Domain Ontology Specification

## Purpose
Define canonical concepts for mapping raw crypto-relevant content to analyzable market events.

## Core entities
- Information Event: real-world occurrence with potential market relevance.
- Story: a specific publication/post describing an event.
- Document: ingested artifact representing one story instance.

## Event categories (initial)
- Protocol/Security (exploits, outages, upgrades)
- Regulatory/Legal (enforcement, approvals, bans)
- Exchange/Market Structure (listings, delistings, outages)
- Treasury/Tokenomics (unlocks, burns, emissions changes)
- Corporate/Institutional (partnerships, adoption announcements)
- Macro/Cross-asset relevant events (when crypto-impacting)

## Impacted assets concept
- Event may affect one or more assets, each with confidence.
- Assets may be explicit (named) or inferred from context.
- Asset impact must include provenance to evidence span/document.

## Provenance requirements
- Every ontology-level claim must reference source document and evidence offsets where possible.
- Derived event records must include parent IDs and immutable hash lineage.

## Clustering concept
Multiple stories may refer to the same underlying event.
- Cluster key is not publisher URL.
- Clustering uses normalized event attributes and temporal/contextual similarity.
- Cluster operations must preserve all source memberships and provenance.

## Abstain / no-signal concept
- System must support explicit abstention when evidence is weak, conflicting, or non-actionable.
- Abstention is first-class output, not an error state.
- Evaluation must account for coverage vs quality tradeoff.
