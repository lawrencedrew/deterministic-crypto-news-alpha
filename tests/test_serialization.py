from __future__ import annotations

from datetime import UTC, datetime

from news_alpha.models import CredibilityTier, Source, SourceKind
from news_alpha.serialization import artifact_sha256_hex, model_to_canonical_json


def _source() -> Source:
    now = datetime(2026, 1, 1, tzinfo=UTC)
    return Source(
        source_id="source_1",
        name="Example",
        kind=SourceKind.NEWS_SITE,
        base_url="https://example.com",
        credibility_tier=CredibilityTier.PRIMARY_MEDIA,
        active=True,
        policy_tags=["a", "b"],
        created_at=now,
        updated_at=now,
    )


def test_canonical_json_is_stable_for_same_model() -> None:
    a = _source()
    b = _source()
    assert model_to_canonical_json(a) == model_to_canonical_json(b)
    assert artifact_sha256_hex(a) == artifact_sha256_hex(b)
