from __future__ import annotations

import shutil
from pathlib import Path

from news_alpha.evaluation import run_evaluation
from news_alpha.evaluation_models import (
    BaselineConfig,
    DecisionCutoffPolicy,
    EvaluationConfig,
)
from news_alpha.event_pipeline import load_parsed_documents, run_event_pipeline


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    fixture_input = root / "tests" / "fixtures" / "frozen_replay" / "input"
    golden_dir = root / "tests" / "fixtures" / "golden"
    work_dir = root / "tests" / "fixtures" / "_tmp_generate"

    if work_dir.exists():
        shutil.rmtree(work_dir)
    work_dir.mkdir(parents=True, exist_ok=True)

    parsed = load_parsed_documents(fixture_input / "parsed_documents.jsonl")
    run_event_pipeline(parsed, work_dir)

    records = work_dir / "records"
    records.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(fixture_input / "raw_documents.jsonl", records / "raw_documents.jsonl")
    shutil.copyfile(fixture_input / "outcomes.jsonl", records / "outcomes.jsonl")

    config = EvaluationConfig(
        evaluation_id="golden_eval",
        horizons=["5m"],
        decision_cutoff_policy=DecisionCutoffPolicy.PUBLISHED_IF_AVAILABLE_ELSE_FIRST_SEEN,
        event_candidate_path=work_dir / "records" / "event_candidates.jsonl",
        market_event_path=work_dir / "records" / "market_events.jsonl",
        raw_document_path=work_dir / "records" / "raw_documents.jsonl",
        outcome_path=work_dir / "records" / "outcomes.jsonl",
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
    run_evaluation(config, work_dir)

    golden_records = golden_dir / "records"
    golden_records.mkdir(parents=True, exist_ok=True)
    for name in [
        "event_candidates.jsonl",
        "market_events.jsonl",
        "evaluation_records.jsonl",
    ]:
        shutil.copyfile(work_dir / "records" / name, golden_records / name)

    shutil.rmtree(work_dir)
    print(f"golden fixtures regenerated at {golden_records}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
