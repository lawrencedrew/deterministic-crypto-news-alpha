from __future__ import annotations

from pathlib import Path

from news_alpha.models import Source
from news_alpha.serialization import write_json_file


class SourceRegistry:
    """Filesystem-backed source registry contract."""

    def __init__(self, registry_path: Path) -> None:
        self._registry_path = registry_path

    def load_all(self) -> list[Source]:
        if not self._registry_path.exists():
            return []
        data = self._registry_path.read_text(encoding="utf-8").strip()
        if not data:
            return []
        # deterministic ordering by source_id on load
        import json

        parsed = json.loads(data)
        items = [Source.model_validate(item) for item in parsed]
        return sorted(items, key=lambda item: item.source_id)

    def save_all(self, sources: list[Source]) -> None:
        dedup: dict[str, Source] = {source.source_id: source for source in sources}
        ordered = [dedup[source_id] for source_id in sorted(dedup)]
        payload = [source.model_dump(mode="json", exclude_none=True) for source in ordered]
        write_json_file(self._registry_path, payload)

    def upsert(self, source: Source) -> None:
        all_sources = self.load_all()
        by_id = {item.source_id: item for item in all_sources}
        by_id[source.source_id] = source
        self.save_all(list(by_id.values()))

    def get(self, source_id: str) -> Source | None:
        for source in self.load_all():
            if source.source_id == source_id:
                return source
        return None
