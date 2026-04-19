# Data Model Specification

## Modeling principles
- Typed canonical entities
- Deterministic serialization
- Explicit provenance lineage
- Immutable raw layer; append-only derived layers where feasible

## Canonical entities

### Source
Defines an admissible content source.
Required fields:
- `source_id` (stable unique ID)
- `name`
- `kind` (news_site, official_blog, social_account, regulator, exchange, etc.)
- `base_url` or canonical handle
- `credibility_tier` (policy-defined)
- `active` (bool)
- `policy_tags` (list)
- `created_at`, `updated_at`

### RawDocument
Immutable captured artifact.
Required fields:
- `raw_document_id`
- `source_id`
- `source_document_id` (publisher-native ID when available)
- `canonical_url`
- `retrieval_method`
- `content_type`
- `raw_content_path` or object reference
- `raw_content_sha256`
- `published_at` (nullable)
- `first_seen_at`
- `ingested_at`
- `metadata` (headers, status, etc.)

Invariants:
- `raw_content_sha256` immutable
- `ingested_at >= first_seen_at`
- `published_at` may be null; if present must not be overwritten by inferred values

### ParsedDocument
Deterministic parse output for one RawDocument.
Required fields:
- `parsed_document_id`
- `raw_document_id`
- `parser_version`
- `processed_at`
- `title`
- `language`
- `body_text`
- `entities` (typed extraction list)
- `parse_warnings`

Invariants:
- deterministic parse for identical raw content + parser version
- one ParsedDocument references exactly one RawDocument

### EventCandidate
Pre-clustering event hypothesis from parsed content.
Required fields:
- `event_candidate_id`
- `parsed_document_id`
- `event_type`
- `event_time_estimate`
- `summary`
- `confidence`
- `evidence`
- `processed_at`

### MarketEvent
Clustered canonical event record.
Required fields:
- `market_event_id`
- `event_type`
- `cluster_members` (EventCandidate IDs)
- `canonical_event_time`
- `status` (open, stabilized, superseded)
- `processed_at`

### AssetImpact
Asset-level impact assertion linked to MarketEvent.
Required fields:
- `asset_impact_id`
- `market_event_id`
- `asset_symbol`
- `impact_direction` (up, down, uncertain)
- `confidence`
- `rationale`
- `provenance_refs`
- `processed_at`

### SignalCandidate
Research-only candidate signal (no execution).
Required fields:
- `signal_candidate_id`
- `market_event_id`
- `asset_symbol`
- `horizon`
- `signal_state` (long_bias, short_bias, abstain)
- `confidence`
- `generated_at`

Constraint:
- signal artifacts must remain disconnected from any execution subsystem.

### EvaluationRecord
Stores evaluation outputs and baseline comparisons.
Required fields:
- `evaluation_record_id`
- `subject_id` (market_event_id or signal_candidate_id)
- `evaluation_config_hash`
- `horizon`
- `metrics`
- `baseline_metrics`
- `processed_at`

## Required timestamp semantics
- `published_at`: publisher-origin time (nullable)
- `first_seen_at`: first observed by research system
- `ingested_at`: persisted into immutable raw store
- `processed_at`: produced by downstream processing stage

These fields must not be conflated or overwritten.

## Validation requirements
- Pydantic models for typed validation
- JSON Schema export for contracts
- Strict field-level validators for timestamp ordering and provenance presence
- Deterministic serialization rules for hashable artifacts
