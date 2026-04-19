# Runbook: Deterministic Fixture Format

Purpose
- Define replay-safe fixture contracts for ingestion/parsing tests and offline research replay.

Supported file formats
- JSONL: one object per line
- JSON: either a top-level array of objects or an object with `records: []`

Required fields per record
- `source_id`: string, must match active source registry/source context
- `content_type`: MIME type
- Payload: one of
  - `text_payload`: UTF-8 text
  - `raw_base64`: base64 encoded bytes

Identifier fields
- `external_document_id` (preferred) OR `source_document_key` (alias)

Timestamp fields
- `first_seen_at`:
  - REQUIRED in replay/backfill mode
  - OPTIONAL in single-run mock-live mode (adapter may assign observation time)
- `published_at`:
  - OPTIONAL
  - Invalid values are treated as null; they must not alter `first_seen_at`

Optional fields
- `url`
- `title`
- `metadata` (arbitrary passthrough object)

Replay integrity rules
1. Backfill/replay must fail closed if `first_seen_at` is missing.
2. Backfill/replay must not use wall-clock `first_seen_at`.
3. Ordering is deterministic by:
   - `first_seen_at`
   - document key (`external_document_id` or `source_document_key`)
   - `url`
4. Parsed and raw outputs must be canonically serialized with stable key ordering.
5. Same fixture input must produce byte-identical JSONL outputs.
