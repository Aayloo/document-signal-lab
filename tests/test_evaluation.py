from __future__ import annotations

import hashlib
import json

from jsonschema import Draft202012Validator

from document_signal_lab.contracts import PROJECT_ROOT
from document_signal_lab.evaluation import FIELD_LABELS, evaluate


def _load(relative: str) -> dict:
    return json.loads((PROJECT_ROOT / relative).read_text(encoding="utf-8"))


def _sha(relative: str) -> str:
    return hashlib.sha256((PROJECT_ROOT / relative).read_bytes()).hexdigest()


def test_evaluation_schema_and_metric_interpretation():
    schema = _load("schemas/baseline_evaluation.schema.json")
    evaluation = _load("data_sources/baseline_evaluation_v1.json")
    Draft202012Validator.check_schema(schema)
    Draft202012Validator(schema).validate(evaluation)
    assert evaluation["metric_interpretation"] == (
        "agreement_with_provisional_agent_assisted_reference_not_human_accuracy"
    )
    assert evaluation["reference_provenance"]["human_reviewed"] is False
    assert evaluation["reference_provenance"]["independent_of_baseline"] is False


def test_evaluation_counts_reconcile():
    evaluation = _load("data_sources/baseline_evaluation_v1.json")
    summary = evaluation["summary"]
    comparisons = evaluation["comparisons"]
    assert summary["comparisons"] == 40
    assert len(comparisons) == 40
    assert len({(item["document_id"], item["field"]) for item in comparisons}) == 40
    assert summary["agreements"] == sum(item["label_matches"] for item in comparisons)
    assert summary["agreement_rate"] == round(summary["agreements"] / 40, 4)
    assert summary["baseline_specific_count"] == sum(
        item["baseline_label"] not in {"unclear", "not_mentioned"}
        for item in comparisons
    )
    assert summary["reference_specific_count"] == sum(
        item["reference_label"] not in {"unclear", "not_mentioned"}
        for item in comparisons
    )
    assert len(evaluation["errors"]) == 40 - summary["agreements"]


def test_evaluation_confusion_matrices_reconcile():
    evaluation = _load("data_sources/baseline_evaluation_v1.json")
    for field, labels in FIELD_LABELS.items():
        matrix = evaluation["confusion_matrices"][field]
        assert set(matrix) == set(labels)
        for row in matrix.values():
            assert set(row) == set(labels)
        total = sum(sum(row.values()) for row in matrix.values())
        diagonal = sum(matrix[label][label] for label in labels)
        assert total == 8
        assert diagonal == evaluation["fields"][field]["agreement_count"]


def test_evaluation_confidence_strata_cover_all_comparisons():
    evaluation = _load("data_sources/baseline_evaluation_v1.json")
    for source in ("reference", "baseline"):
        strata = evaluation["confidence_strata"][source]
        assert sum(item["n"] for item in strata.values()) == 40
        assert sum(item["agreement_count"] for item in strata.values()) == evaluation[
            "summary"
        ]["agreements"]


def test_evaluation_error_taxonomy_and_provenance():
    evaluation = _load("data_sources/baseline_evaluation_v1.json")
    allowed = {
        "baseline_abstention_missed_reference_label",
        "baseline_specific_label_against_reference_abstention",
        "abstention_state_mismatch",
        "conflicting_specific_labels",
    }
    assert {item["error_category"] for item in evaluation["errors"]} <= allowed
    assert evaluation["baseline_sha256"] == _sha(
        "data_sources/deterministic_baseline_v1.json"
    )
    assert evaluation["reference_batch_sha256"] == _sha(
        "annotations/batch_01/batch.json"
    )


def test_evaluation_is_reproducible():
    baseline = _load("data_sources/deterministic_baseline_v1.json")
    reference = _load("annotations/batch_01/batch.json")
    persisted = _load("data_sources/baseline_evaluation_v1.json")
    rebuilt = evaluate(
        baseline,
        reference,
        persisted["baseline_sha256"],
        persisted["reference_batch_sha256"],
    )
    assert rebuilt["comparisons"] == persisted["comparisons"]
    assert rebuilt["summary"] == persisted["summary"]


def test_evaluation_contains_no_llm_or_backtest_code():
    source_files = {
        path.name for path in (PROJECT_ROOT / "src" / "document_signal_lab").glob("*.py")
    }
    assert "evaluation.py" in source_files
    assert "llm.py" not in source_files
    assert "overlay.py" not in source_files
    assert "backtest.py" not in source_files


def test_day7_log_records_pilot_scope():
    log = (PROJECT_ROOT / "logs" / "PROJECT_LOG.md").read_text(encoding="utf-8")
    assert "## Day 7 — 2026-12-07" in log
    assert "Day 8 唯一动作" in log
    assert "2026-12-08" in log
    assert "不调用 LLM" in log or "Do not call an LLM" in log
    assert "human accuracy" in log.lower() or "人工准确率" in log

