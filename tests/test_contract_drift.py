from __future__ import annotations

from pathlib import Path

from news_alpha.schema_export import export_all_schemas


def test_exported_schemas_match_committed_schemas(tmp_path: Path) -> None:
    generated = tmp_path / "schemas"
    export_all_schemas(generated)

    root = Path(__file__).resolve().parents[1]
    committed = root / "schemas"

    for schema in sorted(committed.glob("*.schema.json")):
        assert (generated / schema.name).exists()
        assert (generated / schema.name).read_bytes() == schema.read_bytes()
