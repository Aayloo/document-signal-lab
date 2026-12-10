from __future__ import annotations

import hashlib
import json

from jsonschema import Draft202012Validator

from document_signal_lab.contracts import ANNOTATION_FIELDS, PROJECT_ROOT
from document_signal_lab.evaluation import evaluate


def _load(relative: str) -> dict:
    return json.loads((PROJECT_ROOT / relative).read_text(encoding="utf-8"))


def _sha(relative: str) -> str:
    return hashlib.sha256((PROJECT_ROOT / relative).read_bytes()).hexdigest()


def test_combined_reference_schema_scope_and_provenance():
    schema = _load("schemas/provisional_reference.schema.json")
    reference = _load("annotations/provisional_reference_v1.json")
    manifest = _load("data_sources/manifest.json")
    Draft202012Validator(schema).validate(reference)
    assert reference["document_count"] == 16
    assert reference["field_record_count"] == 80
    assert reference["human_reviewed"] is False
    assert reference["baseline_visible"] is True
    assert reference["independent_of_baseline"] is False
    assert [item["document_id"] for item in reference["documents"]] == [
        item["document_id"] for item in manifest["documents"]
    ]
    assert sum(len(item["fields"]) for item in reference["documents"]) == 80
    assert all(set(item["fields"]) == set(ANNOTATION_FIELDS) for item in reference["documents"])


def test_combined_reference_provenance_hashes_reconcile():
    reference = _load("annotations/provisional_reference_v1.json")
    assert reference["source_manifest_sha256"] == _sha("data_sources/manifest.json")
    assert reference["evidence_catalog_sha256"] == _sha(
        "data_sources/evidence_catalog.json"
    )
    assert reference["baseline_sha256"] == _sha(
        "data_sources/deterministic_baseline_v1.json"
    )
    for batch in reference["source_batches"]:
        assert batch["sha256"] == _sha(batch["path"])
        assert batch["document_count"] == 8


def test_full_evaluation_schema_and_comparison_count():
    schema = _load("schemas/baseline_evaluation.schema.json")
    evaluation = _load("data_sources/baseline_evaluation_full_v1.json")
    Draft202012Validator(schema).validate(evaluation)
    assert evaluation["summary"]["documents"] == 16
    assert evaluation["summary"]["comparisons"] == 80
    assert len(evaluation["comparisons"]) == 80
    assert evaluation["metric_interpretation"] == (
        "agreement_with_provisional_agent_assisted_reference_not_human_accuracy"
    )
    assert evaluation["reference_provenance"]["human_reviewed"] is False
    assert evaluation["reference_provenance"]["independent_of_baseline"] is False


def test_full_evaluation_counts_reconcile():
    evaluation = _load("data_sources/baseline_evaluation_full_v1.json")
    summary = evaluation["summary"]
    agreements = sum(item["label_matches"] for item in evaluation["comparisons"])
    assert summary["agreements"] == agreements
    assert summary["agreement_rate"] == round(agreements / 80, 4)
    assert len(evaluation["errors"]) == 80 - agreements
    for field in ANNOTATION_FIELDS:
        field_rows = [
            item for item in evaluation["comparisons"] if item["field"] == field
        ]
        assert len(field_rows) == 16
        assert evaluation["fields"][field]["agreement_count"] == sum(
            item["label_matches"] for item in field_rows
        )


def test_full_evaluation_is_reproducible():
    baseline = _load("data_sources/deterministic_baseline_v1.json")
    reference = _load("annotations/provisional_reference_v1.json")
    persisted = _load("data_sources/baseline_evaluation_full_v1.json")
    rebuilt = evaluate(
        baseline,
        reference,
        persisted["baseline_sha256"],
        persisted["reference_batch_sha256"],
    )
    assert rebuilt["summary"] == persisted["summary"]
    assert rebuilt["fields"] == persisted["fields"]
    assert rebuilt["errors"] == persisted["errors"]


def test_day10_log_records_full_reference_scope():
    log = (PROJECT_ROOT / "logs" / "PROJECT_LOG.md").read_text(encoding="utf-8")
    assert "## Day 10 — 2026-12-10" in log
    assert "Day 11 唯一动作" in log
    assert "2026-12-11" in log
    assert "point-in-time" in log.lower()
    assert "不调用真实模型" in log or "Do not call a real model" in log

