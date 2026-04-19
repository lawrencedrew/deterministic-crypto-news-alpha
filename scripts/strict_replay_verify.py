from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

from news_alpha.evaluation import run_evaluation
from news_alpha.evaluation_models import (
    BaselineConfig,
    DecisionCutoffPolicy,
    EvaluationConfig,
)
from news_alpha.event_pipeline import load_parsed_documents, run_event_pipeline
from news_alpha.schema_export import export_all_schemas


def _run(cmd: list[str], cwd: Path) -> None:
    print("+", " ".join(cmd))
    subprocess.run(cmd, cwd=cwd, check=True)


def _compare_bytes(a: Path, b: Path) -> None:
    if a.read_bytes() != b.read_bytes():
        raise SystemExit(f"artifact drift detected: {a} != {b}")


def _schema_consistency_check(root: Path) -> None:
    tmp = root / "tests" / "fixtures" / "_tmp_schema_check"
    if tmp.exists():
        shutil.rmtree(tmp)
    tmp.mkdir(parents=True, exist_ok=True)
    export_all_schemas(tmp)

    for schema_path in sorted((root / "schemas").glob("*.schema.json")):
        generated = tmp / schema_path.name
        if not generated.exists():
            raise SystemExit(f"missing generated schema: {schema_path.name}")
        _compare_bytes(schema_path, generated)

    shutil.rmtree(tmp)


def _run_replay(root: Path, target_dir: Path) -> None:
    fixture_input = root / "tests" / "fixtures" / "frozen_replay" / "input"
    parsed = load_parsed_documents(fixture_input / "parsed_documents.jsonl")
    run_event_pipeline(parsed, target_dir)

    records = target_dir / "records"
    records.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(fixture_input / "raw_documents.jsonl", records / "raw_documents.jsonl")
    shutil.copyfile(fixture_input / "outcomes.jsonl", records / "outcomes.jsonl")

    config = EvaluationConfig(
        evaluation_id="strict_verify",
        horizons=["5m"],
        decision_cutoff_policy=DecisionCutoffPolicy.PUBLISHED_IF_AVAILABLE_ELSE_FIRST_SEEN,
        event_candidate_path=records / "event_candidates.jsonl",
        market_event_path=records / "market_events.jsonl",
        raw_document_path=records / "raw_documents.jsonl",
        outcome_path=records / "outcomes.jsonl",
        baseline=BaselineConfig(
            include_always_abstain=True,
            include_constant_prior=True,
            include_coverage_random=True,
            random_seed=7,
            allow_slice_learning=False,
        ),
        serialization_version="v1",
        evaluator_version="v1",
        fail_on_unknown_fields=True,
        allow_published_time_for_cutoff=True,
    )
    run_evaluation(config, target_dir)


def main() -> int:
    root = Path(__file__).resolve().parents[1]

    _run([".venv/bin/ruff", "check", "."], root)
    _run([".venv/bin/mypy", "src", "tests"], root)
    _run([".venv/bin/pytest", "-q"], root)

    _run([".venv/bin/python", "-m", "news_alpha", "export-schemas", "--out-dir", "schemas"], root)
    _schema_consistency_check(root)

    tmp_root = root / "tests" / "fixtures" / "_tmp_strict_verify"
    run1 = tmp_root / "run1"
    run2 = tmp_root / "run2"
    if tmp_root.exists():
        shutil.rmtree(tmp_root)
    run1.mkdir(parents=True, exist_ok=True)
    run2.mkdir(parents=True, exist_ok=True)

    _run_replay(root, run1)
    _run_replay(root, run2)

    for name in ["event_candidates.jsonl", "market_events.jsonl", "evaluation_records.jsonl"]:
        _compare_bytes(run1 / "records" / name, run2 / "records" / name)

    shutil.rmtree(tmp_root)
    print("strict replay verification passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
