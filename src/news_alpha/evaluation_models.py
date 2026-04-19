from __future__ import annotations

import hashlib
from datetime import UTC, datetime
from enum import StrEnum
from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field, field_validator

from news_alpha.serialization import canonical_json_dumps


def _stable_path_label(path: Path) -> str:
    parts = path.as_posix().split("/")
    if "records" in parts:
        idx = parts.index("records")
        return "/".join(parts[idx:])
    return path.name


class DecisionCutoffPolicy(StrEnum):
    FIRST_SEEN_ONLY = "first_seen_only"
    PUBLISHED_IF_AVAILABLE_ELSE_FIRST_SEEN = "published_if_available_else_first_seen"


class OutcomeTrend(StrEnum):
    UP = "up"
    DOWN = "down"
    FLAT = "flat"


class BaselineConfig(BaseModel):
    model_config = ConfigDict(extra="forbid", validate_assignment=True)

    include_always_abstain: bool = True
    include_constant_prior: bool = True
    constant_prior_direction: OutcomeTrend = OutcomeTrend.UP
    include_coverage_random: bool = True
    random_seed: int = 0
    allow_slice_learning: bool = False


class EvaluationConfig(BaseModel):
    model_config = ConfigDict(extra="forbid", validate_assignment=True)

    evaluation_id: str | None = None
    horizons: list[str] = Field(min_length=1)
    decision_cutoff_policy: DecisionCutoffPolicy
    event_candidate_path: Path
    market_event_path: Path
    raw_document_path: Path
    outcome_path: Path
    baseline: BaselineConfig
    serialization_version: str
    evaluator_version: str
    fail_on_unknown_fields: bool = True
    allow_published_time_for_cutoff: bool = True

    def config_hash(self) -> str:
        payload = self.model_dump(mode="json", exclude_none=True)
        payload["event_candidate_path"] = _stable_path_label(self.event_candidate_path)
        payload["market_event_path"] = _stable_path_label(self.market_event_path)
        payload["raw_document_path"] = _stable_path_label(self.raw_document_path)
        payload["outcome_path"] = _stable_path_label(self.outcome_path)
        canonical = canonical_json_dumps(payload)
        return hashlib.sha256(canonical.encode("utf-8")).hexdigest()

    def resolved_evaluation_id(self) -> str:
        if self.evaluation_id:
            return self.evaluation_id
        return f"eval_{self.config_hash()[:16]}"


class OutcomeRecord(BaseModel):
    model_config = ConfigDict(extra="forbid", validate_assignment=True)

    outcome_id: str
    asset_symbol: str
    horizon: str
    decision_time: datetime
    outcome_window_start: datetime
    outcome_window_end: datetime
    realized_return: float
    directional_label: OutcomeTrend
    provenance: dict[str, str]

    @field_validator("decision_time", "outcome_window_start", "outcome_window_end", mode="before")
    @classmethod
    def _normalize_dt(cls, value: datetime | str) -> datetime:
        parsed = datetime.fromisoformat(value) if isinstance(value, str) else value
        if parsed.tzinfo is None:
            raise ValueError("outcome timestamps must be timezone-aware")
        return parsed.astimezone(UTC)
