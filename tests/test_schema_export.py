from __future__ import annotations

from pathlib import Path

import jsonschema

from news_alpha.models import MODEL_REGISTRY
from news_alpha.schema_export import export_all_schemas


def test_exported_schemas_validate_minimal_instances(tmp_path: Path) -> None:
    out_dir = tmp_path / "schemas"
    exported = export_all_schemas(out_dir)
    assert len(exported) == len(MODEL_REGISTRY)

    instances = {
        "Source": {
            "source_id": "s1",
            "name": "Example",
            "kind": "news_site",
            "base_url": "https://example.com",
            "credibility_tier": "official",
            "active": True,
            "policy_tags": [],
            "created_at": "2026-01-01T00:00:00+00:00",
            "updated_at": "2026-01-01T00:00:00+00:00",
        },
        "RawDocument": {
            "raw_document_id": "raw_1",
            "source_id": "s1",
            "canonical_url": "https://example.com/doc",
            "retrieval_method": "adapter",
            "content_type": "text/plain",
            "raw_content_path": "artifacts/raw/s1/raw_1.bin",
            "raw_content_sha256": "a" * 64,
            "first_seen_at": "2026-01-01T00:00:00+00:00",
            "ingested_at": "2026-01-01T00:01:00+00:00",
            "metadata": {},
        },
        "ParsedDocument": {
            "parsed_document_id": "p1",
            "raw_document_id": "raw_1",
            "raw_content_sha256": "a" * 64,
            "parser_name": "plaintext",
            "parser_version": "1.0.0",
            "processed_at": "2026-01-01T00:02:00+00:00",
            "title": "headline",
            "language": "en",
            "body_text": "body",
            "entities": [],
            "parse_warnings": [],
            "provenance_refs": [{"raw_document_id": "raw_1", "raw_content_sha256": "a" * 64}],
        },
        "EventCandidate": {
            "event_candidate_id": "ec1",
            "parsed_document_id": "p1",
            "event_type": "regulatory_legal",
            "extraction_status": "classified",
            "summary": "summary",
            "confidence": 0.9,
            "evidence": ["line1"],
            "candidate_asset_impacts": [],
            "rule_trace": ["matched:regulatory_legal:sec"],
            "processed_at": "2026-01-01T00:03:00+00:00",
            "provenance_refs": [{"raw_document_id": "raw_1", "raw_content_sha256": "a" * 64}],
        },
        "MarketEvent": {
            "market_event_id": "me1",
            "event_type": "regulatory_legal",
            "cluster_key": "regulatory_legal|BTC|sec approves etf",
            "cluster_members": ["ec1"],
            "status": "open",
            "processed_at": "2026-01-01T00:04:00+00:00",
            "provenance_refs": [{"raw_document_id": "raw_1", "raw_content_sha256": "a" * 64}],
        },
        "AssetImpact": {
            "asset_impact_id": "ai1",
            "market_event_id": "me1",
            "asset_symbol": "BTC",
            "impact_direction": "up",
            "confidence": 0.8,
            "rationale": "test",
            "provenance_refs": [{"raw_document_id": "raw_1", "raw_content_sha256": "a" * 64}],
            "processed_at": "2026-01-01T00:05:00+00:00",
        },
        "SignalCandidate": {
            "signal_candidate_id": "sc1",
            "market_event_id": "me1",
            "asset_symbol": "BTC",
            "horizon": "15m",
            "signal_state": "abstain",
            "confidence": 0.3,
            "generated_at": "2026-01-01T00:06:00+00:00",
            "provenance_refs": [{"raw_document_id": "raw_1", "raw_content_sha256": "a" * 64}],
        },
        "EvaluationRecord": {
            "evaluation_record_id": "ev1",
            "subject_id": "sc1",
            "evaluation_config_hash": "f" * 64,
            "horizon": "1h",
            "metrics": {"auc": 0.5},
            "baseline_metrics": {"abstain": 0.0},
            "processed_at": "2026-01-01T00:07:00+00:00",
            "provenance_refs": [{"raw_document_id": "raw_1", "raw_content_sha256": "a" * 64}],
        },
    }

    for name, cls in MODEL_REGISTRY.items():
        schema_path = out_dir / f"{name}.schema.json"
        schema = cls.model_json_schema()
        assert schema_path.exists()
        jsonschema.validate(instances[name], schema)
