from __future__ import annotations

import csv
import hashlib
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator, ValidationError

from document_signal_lab.contracts import (
    ANNOTATION_FIELDS,
    PROJECT_ROOT,
    load_annotation_template,
    load_json,
    validate_candidate_manifest,
    validate_integration_config,
    validate_project_config,
)


def _manifest() -> dict:
    return load_json(PROJECT_ROOT / "data_sources" / "manifest.json")


def _valid_annotation() -> dict:
    field = lambda label: {
        "label": label,
        "confidence": "high",
        "evidence": [{"locator": "page 1, paragraph 2", "quote": "short exact quote", "quote_is_exact": True}],
        "rationale": "The cited sentence supports the categorical label.",
    }
    return {
        "document_id": "FED_FOMC_001",
        "source": {
            "publisher": "Example central bank",
            "title": "Example policy statement",
            "source_url": "https://example.org/statement",
            "publication_date": "2026-01-15",
            "publication_timezone": "America/New_York",
            "available_at_utc": "2026-01-15T19:00:00Z",
            "retrieved_at_utc": "2026-01-16T01:00:00Z",
            "sha256": "a" * 64,
        },
        "text_route": "pdf_text_layer",
        "fields": {
            "market_stance": field("neutral"),
            "inflation_focus": field("near_target"),
            "rate_direction": field("hold"),
            "risk_appetite": field("maintain"),
            "horizon": field("3_12_months"),
        },
        "human_reviewed": False,
        "reviewer_id": None,
        "reviewed_at_utc": None,
        "direct_trade_instruction": False,
        "notes": "Template validation only.",
    }


def test_source_manifest_is_bounded_frozen_and_public():
    manifest = _manifest()
    validate_candidate_manifest(manifest)
    assert 10 <= len(manifest["documents"]) <= 20
    assert manifest["frozen_count"] == 16
    assert manifest["scope"]["employer_data"] is False
    assert manifest["scope"]["paid_or_restricted_content"] is False
    assert len({item["direct_url"] for item in manifest["documents"]}) == 16
    assert len({item["sha256"] for item in manifest["documents"]}) == 16


def test_source_manifest_covers_multiple_evidence_types_and_publishers():
    documents = _manifest()["documents"]
    assert len({item["document_family"] for item in documents}) >= 4
    assert len({item["publisher"] for item in documents}) >= 4
    assert any("statement" in item["document_family"] for item in documents)
    assert any("report" in item["document_family"] for item in documents)


def test_source_manifest_reconciles_local_files_when_present():
    manifest = _manifest()
    raw_directory = PROJECT_ROOT / manifest["scope"]["raw_local_directory"]
    if not raw_directory.exists():
        pytest.skip("Local raw evidence is intentionally gitignored.")
    for document in manifest["documents"]:
        local_file = PROJECT_ROOT / document["local_file"]
        assert local_file.exists(), local_file
        payload = local_file.read_bytes()
        assert len(payload) == document["bytes"]
        assert hashlib.sha256(payload).hexdigest() == document["sha256"]


def test_pdf_documents_have_a_text_layer_and_need_no_ocr():
    pdf_documents = [item for item in _manifest()["documents"] if item["format"] == "pdf"]
    assert pdf_documents
    assert all(item["text_route"] == "pdf_text_layer" for item in pdf_documents)
    assert all(item["has_text_layer"] is True for item in pdf_documents)
    assert all(item["field_extraction_status"] == "not_started_day2_scope" for item in _manifest()["documents"])


def test_project_and_l1_contracts_keep_overlay_small():
    project = load_json(PROJECT_ROOT / "configs" / "project.json")
    integration = load_json(PROJECT_ROOT / "configs" / "l1_integration.json")
    validate_project_config(project)
    validate_integration_config(integration)
    assert integration["overlay_total_abs_min"] == 0.03
    assert integration["overlay_total_abs_max"] == 0.05
    assert integration["overlay_mapping_status"] == "frozen_before_market_results"
    assert integration["decision_cutoff_hkt"] == "17:00"


def test_annotation_template_matches_manifest_and_has_blank_labels():
    manifest_ids = {item["document_id"] for item in _manifest()["documents"]}
    rows = load_annotation_template(PROJECT_ROOT / "annotations" / "human_labels.template.csv")
    assert {row["document_id"] for row in rows} == manifest_ids
    assert len(rows) == len(manifest_ids)
    for row in rows:
        assert row["review_status"] == "candidate_not_reviewed"
        assert all(row[field] == "" for field in ANNOTATION_FIELDS)


def test_annotation_schema_accepts_evidence_backed_record():
    schema = load_json(PROJECT_ROOT / "schemas" / "document_annotation.schema.json")
    Draft202012Validator.check_schema(schema)
    Draft202012Validator(schema).validate(_valid_annotation())


def test_annotation_schema_rejects_trade_instruction_and_missing_evidence():
    schema = load_json(PROJECT_ROOT / "schemas" / "document_annotation.schema.json")
    validator = Draft202012Validator(schema)

    trade = _valid_annotation()
    trade["direct_trade_instruction"] = True
    with pytest.raises(ValidationError):
        validator.validate(trade)

    missing_evidence = _valid_annotation()
    missing_evidence["fields"]["market_stance"]["evidence"] = []
    with pytest.raises(ValidationError):
        validator.validate(missing_evidence)


def test_monthly_signal_schema_requires_availability_and_sources():
    schema = load_json(PROJECT_ROOT / "schemas" / "monthly_signal.schema.json")
    Draft202012Validator.check_schema(schema)
    field = {
        "label": "neutral",
        "support_count": 2,
        "coverage": 1.0,
        "dispersion": 0.0,
        "status": "directional",
        "label_counts": {"neutral": 2},
    }
    row = {
        "decision_date": "2026-01-30",
        "decision_cutoff_hkt": "17:00:00",
        "decision_cutoff_utc": "2026-01-30T09:00:00Z",
        "available_at_utc": "2026-01-30T08:00:00Z",
        "source_document_ids": ["FED_FOMC_001", "BIS_QR_001"],
        "document_count": 2,
        "fields": {name: field for name in ANNOTATION_FIELDS},
        "overlay_eligible": True,
        "human_override": False,
        "direct_trade_instruction": False,
        "staleness_days_max": 30,
        "aggregation_rule": "one_direction_if_unanimous_else_mixed",
        "reference_status": "provisional_reference_complete_pending_independent_human_review",
    }
    Draft202012Validator(schema).validate(row)


def test_current_pipeline_keeps_llm_disabled_and_uses_l1_adapter():
    source_files = {path.name for path in (PROJECT_ROOT / "src" / "document_signal_lab").glob("*.py")}
    assert "extract.py" in source_files
    assert "classify.py" not in source_files
    assert "llm.py" not in source_files
    assert "overlay.py" in source_files
    assert "backtest.py" not in source_files
    assert "l1_adapter.py" in source_files
    readme = " ".join((PROJECT_ROOT / "README.md").read_text(encoding="utf-8").lower().split())
    assert "no external model has been called" in readme
    assert "comparison is simulated paper research" in readme
    assert "not investment advice" in readme
    assert "employer data" in readme


def test_project_log_has_day_one_evidence_and_unique_next_action():
    log = (PROJECT_ROOT / "logs" / "PROJECT_LOG.md").read_text(encoding="utf-8")
    assert "## Day 1 — 2026-11-27" in log
    assert "## Day 2 — 2026-11-30" in log
    assert "已完成" in log
    assert "验证结果" in log
    assert "未完成风险" in log
    assert "Day 2 唯一动作" in log
    assert "Day 3 唯一动作" in log
    assert "2026-11-30" in log
    assert "2026-12-01" in log


def test_no_probable_employer_terms_are_present_in_versioned_text():
    forbidden = ("再保险业务", "JEV", "System One", "内部字段", "雇主内部数据")
    candidates = [
        PROJECT_ROOT / "README.md",
        PROJECT_ROOT / "docs" / "PROJECT_PLAN.md",
        PROJECT_ROOT / "docs" / "INTEGRATION.md",
        PROJECT_ROOT / "data_sources" / "manifest.json",
        PROJECT_ROOT / "data_sources" / "README.md",
    ]
    combined = "\n".join(path.read_text(encoding="utf-8") for path in candidates)
    assert not any(term in combined for term in forbidden)

