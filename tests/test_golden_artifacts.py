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


def _run_frozen_pipeline(output_dir: Path) -> None:
    root = Path(__file__).resolve().parents[1]
    frozen_input = root / "tests" / "fixtures" / "frozen_replay" / "input"

    parsed = load_parsed_documents(frozen_input / "parsed_documents.jsonl")
    run_event_pipeline(parsed, output_dir)

    records = output_dir / "records"
    records.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(frozen_input / "raw_documents.jsonl", records / "raw_documents.jsonl")
    shutil.copyfile(frozen_input / "outcomes.jsonl", records / "outcomes.jsonl")

    config = EvaluationConfig(
        evaluation_id="golden_eval",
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
    run_evaluation(config, output_dir)


def test_golden_event_and_evaluation_artifacts_are_byte_stable(tmp_path: Path) -> None:
    _run_frozen_pipeline(tmp_path)

    root = Path(__file__).resolve().parents[1]
    golden = root / "tests" / "fixtures" / "golden" / "records"
    produced = tmp_path / "records"

    for name in [
        "event_candidates.jsonl",
        "market_events.jsonl",
        "evaluation_records.jsonl",
    ]:
        assert (produced / name).read_bytes() == (golden / name).read_bytes()
