# Runbook: Deterministic Event Extraction and Clustering Rules

Purpose
- Define inspectable, deterministic Phase 3 rules for building EventCandidate and MarketEvent artifacts.

Rule-based extraction only
- No LLMs, embeddings, or opaque semantic inference.
- Classification and extraction are keyword/rule-table based.

EventType enum (provisional)
- protocol_security
- regulatory_legal
- exchange_market_structure
- treasury_tokenomics
- corporate_institutional
- macro_cross_asset
- other_unknown

CandidateStatus enum
- classified
- abstain_insufficient_information

EventCandidate rules
1. Exactly one EventCandidate is created per ParsedDocument in Phase 3 baseline pipeline.
2. EventCandidate must keep parsed_document_id and provenance_refs from ParsedDocument.
3. Evidence snippets are deterministic line/sentence extracts.
4. Asset mentions use deterministic symbol/name matching; symbols are normalized uppercase.
5. If no rule matches, event_type=other_unknown and status=abstain_insufficient_information.

Candidate AssetImpact rules
- Derived only from deterministic mention extraction.
- impact_direction defaults to uncertain.
- confidence is rule-based and explainable only.
- no price impact estimation in this phase.

Clustering rules (conservative)
1. Never merge RawDocument or ParsedDocument records.
2. Cluster only EventCandidate records into MarketEvent.
3. Singleton clusters are always allowed.
4. Ambiguous candidates must remain separate (prefer false split over false merge).
5. Cluster membership ordering is lexicographic by event_candidate_id.
6. market_event_id is deterministic from canonical cluster key + sorted member IDs.
7. MarketEvent provenance_refs is the union of member provenance refs (stable-sorted).
