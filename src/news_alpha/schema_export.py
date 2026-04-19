from __future__ import annotations

from pathlib import Path

from news_alpha.models import MODEL_REGISTRY
from news_alpha.serialization import write_json_file


def export_all_schemas(output_dir: Path) -> list[Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    for model_name in sorted(MODEL_REGISTRY):
        model_cls = MODEL_REGISTRY[model_name]
        schema = model_cls.model_json_schema()
        destination = output_dir / f"{model_name}.schema.json"
        write_json_file(destination, schema)
        written.append(destination)
    return written
