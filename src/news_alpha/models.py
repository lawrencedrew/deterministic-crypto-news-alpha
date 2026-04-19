from __future__ import annotations

from datetime import UTC, datetime
from enum import StrEnum
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class SourceKind(StrEnum):
    NEWS_SITE = "news_site"
    OFFICIAL_BLOG = "official_blog"
    SOCIAL_ACCOUNT = "social_account"
    REGULATOR = "regulator"
    EXCHANGE = "exchange"
    AGGREGATOR = "aggregator"
    OTHER = "other"


class CredibilityTier(StrEnum):
    OFFICIAL = "official"
    PRIMARY_MEDIA = "primary_media"
    AGGREGATOR = "aggregator"
    SOCIAL = "social"
    UNKNOWN = "unknown"


class EventStatus(StrEnum):
    OPEN = "open"
    STABILIZED = "stabilized"
    SUPERSEDED = "superseded"


class EventType(StrEnum):
    PROTOCOL_SECURITY = "protocol_security"
    REGULATORY_LEGAL = "regulatory_legal"
    EXCHANGE_MARKET_STRUCTURE = "exchange_market_structure"
    TREASURY_TOKENOMICS = "treasury_tokenomics"
    CORPORATE_INSTITUTIONAL = "corporate_institutional"
    MACRO_CROSS_ASSET = "macro_cross_asset"
    OTHER_UNKNOWN = "other_unknown"


class CandidateStatus(StrEnum):
    CLASSIFIED = "classified"
    ABSTAIN_INSUFFICIENT_INFORMATION = "abstain_insufficient_information"


class ImpactDirection(StrEnum):
    UP = "up"
    DOWN = "down"
    UNCERTAIN = "uncertain"


class SignalState(StrEnum):
    LONG_BIAS = "long_bias"
    SHORT_BIAS = "short_bias"
    ABSTAIN = "abstain"


class Horizon(StrEnum):
    H5M = "5m"
    H15M = "15m"
    H1H = "1h"
    H4H = "4h"
    H24H = "24h"


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid", validate_assignment=True)


class ProvenanceRef(StrictModel):
    raw_document_id: str
    raw_content_sha256: str
    note: str | None = None

    @field_validator("raw_content_sha256")
    @classmethod
    def _validate_sha256(cls, value: str) -> str:
        lowered = value.lower()
        if len(lowered) != 64 or any(ch not in "0123456789abcdef" for ch in lowered):
            raise ValueError("raw_content_sha256 must be a 64-char lowercase hex string")
        return lowered


class Source(StrictModel):
    source_id: str
    name: str
    kind: SourceKind
    base_url: str
    credibility_tier: CredibilityTier
    active: bool = True
    policy_tags: list[str] = Field(default_factory=list)
    created_at: datetime
    updated_at: datetime


class RawDocument(StrictModel):
    raw_document_id: str
    source_id: str
    source_document_id: str | None = None
    canonical_url: str
    retrieval_method: str
    content_type: str
    raw_content_path: str
    raw_content_sha256: str
    published_at: datetime | None = None
    first_seen_at: datetime
    ingested_at: datetime
    metadata: dict[str, Any] = Field(default_factory=dict)

    @field_validator("published_at", "first_seen_at", "ingested_at", mode="before")
    @classmethod
    def _ensure_datetime(cls, value: datetime | str | None) -> datetime | None:
        if value is None:
            return None
        parsed = datetime.fromisoformat(value) if isinstance(value, str) else value
        if parsed.tzinfo is None:
            raise ValueError("timestamps must be timezone-aware")
        return parsed.astimezone(UTC)

    @field_validator("raw_content_sha256")
    @classmethod
    def _validate_sha256(cls, value: str) -> str:
        lowered = value.lower()
        if len(lowered) != 64 or any(ch not in "0123456789abcdef" for ch in lowered):
            raise ValueError("raw_content_sha256 must be a 64-char lowercase hex string")
        return lowered

    @model_validator(mode="after")
    def _validate_time_order(self) -> RawDocument:
        if self.ingested_at < self.first_seen_at:
            raise ValueError("ingested_at must be >= first_seen_at")
        return self


class ParsedDocument(StrictModel):
    parsed_document_id: str
    raw_document_id: str
    raw_content_sha256: str
    parser_name: str
    parser_version: str
    processed_at: datetime
    title: str
    language: str
    body_text: str
    entities: list[dict[str, Any]] = Field(default_factory=list)
    parse_warnings: list[str] = Field(default_factory=list)
    provenance_refs: list[ProvenanceRef] = Field(min_length=1)


class CandidateAssetImpact(StrictModel):
    asset_symbol: str
    impact_direction: ImpactDirection
    confidence: float = Field(ge=0.0, le=1.0)
    rationale: str
    provenance_refs: list[ProvenanceRef] = Field(min_length=1)
    chain_network: str | None = None

    @field_validator("asset_symbol")
    @classmethod
    def _normalize_asset_symbol(cls, value: str) -> str:
        normalized = value.strip().upper()
        if not normalized:
            raise ValueError("asset_symbol cannot be empty")
        return normalized


class EventCandidate(StrictModel):
    event_candidate_id: str
    parsed_document_id: str
    event_type: EventType
    extraction_status: CandidateStatus
    event_time_estimate: datetime | None = None
    summary: str
    confidence: float = Field(ge=0.0, le=1.0)
    evidence: list[str] = Field(min_length=1)
    candidate_asset_impacts: list[CandidateAssetImpact] = Field(default_factory=list)
    rule_trace: list[str] = Field(default_factory=list)
    processed_at: datetime
    provenance_refs: list[ProvenanceRef] = Field(min_length=1)


class MarketEvent(StrictModel):
    market_event_id: str
    event_type: EventType
    cluster_key: str | None = None
    cluster_members: list[str] = Field(min_length=1)
    canonical_event_time: datetime | None = None
    status: EventStatus
    processed_at: datetime
    provenance_refs: list[ProvenanceRef] = Field(min_length=1)


class AssetImpact(StrictModel):
    asset_impact_id: str
    market_event_id: str
    asset_symbol: str
    impact_direction: ImpactDirection
    confidence: float = Field(ge=0.0, le=1.0)
    rationale: str
    provenance_refs: list[ProvenanceRef] = Field(min_length=1)
    processed_at: datetime
    chain_network: str | None = None

    @field_validator("asset_symbol")
    @classmethod
    def _normalize_asset_symbol(cls, value: str) -> str:
        normalized = value.strip().upper()
        if not normalized:
            raise ValueError("asset_symbol cannot be empty")
        return normalized


class SignalCandidate(StrictModel):
    signal_candidate_id: str
    market_event_id: str
    asset_symbol: str
    horizon: Horizon
    signal_state: SignalState
    confidence: float = Field(ge=0.0, le=1.0)
    generated_at: datetime
    provenance_refs: list[ProvenanceRef] = Field(min_length=1)
    chain_network: str | None = None

    @field_validator("asset_symbol")
    @classmethod
    def _normalize_asset_symbol(cls, value: str) -> str:
        normalized = value.strip().upper()
        if not normalized:
            raise ValueError("asset_symbol cannot be empty")
        return normalized


class EvaluationRecord(StrictModel):
    evaluation_record_id: str
    subject_id: str
    evaluation_config_hash: str
    horizon: Horizon
    metrics: dict[str, float]
    baseline_metrics: dict[str, float]
    processed_at: datetime
    provenance_refs: list[ProvenanceRef] = Field(min_length=1)


MODEL_REGISTRY: dict[str, type[BaseModel]] = {
    "Source": Source,
    "RawDocument": RawDocument,
    "ParsedDocument": ParsedDocument,
    "EventCandidate": EventCandidate,
    "MarketEvent": MarketEvent,
    "AssetImpact": AssetImpact,
    "SignalCandidate": SignalCandidate,
    "EvaluationRecord": EvaluationRecord,
}
