from __future__ import annotations

import hashlib
import json
from datetime import datetime, timedelta, timezone

from jsonschema import Draft202012Validator

from document_signal_lab.contracts import PROJECT_ROOT
from document_signal_lab.signals import DIRECTION_FIELDS, FIELDS, build_monthly_signals


def _load(relative: str) -> dict:
    return json.loads((PROJECT_ROOT / relative).read_text(encoding="utf-8"))


def _sha(relative: str) -> str:
    return hashlib.sha256((PROJECT_ROOT / relative).read_bytes()).hexdigest()


def test_monthly_signal_table_scope_and_provenance():
    table = _load("data_sources/monthly_signal_table_v1.json")
    reference = _load("annotations/provisional_reference_v1.json")
    assert table["schema_version"] == "monthly-signal-table-v1"
    assert table["summary"]["rows"] == 23
    assert table["rows"][0]["decision_date"] == "2025-01-31"
    assert table["rows"][-1]["decision_date"] == "2026-11-30"
    assert table["human_reviewed"] is False
    assert table["independent_of_baseline"] is False
    assert table["reference_status"] == reference["status"]
    assert table["reference_sha256"] == _sha(
        "annotations/provisional_reference_v1.json"
    )
    assert table["config_sha256"] == _sha("configs/monthly_signal_v1.json")


def test_every_monthly_row_matches_schema_and_contains_five_fields():
    schema = _load("schemas/monthly_signal.schema.json")
    table = _load("data_sources/monthly_signal_table_v1.json")
    validator = Draft202012Validator(schema)
    for row in table["rows"]:
        validator.validate(row)
        assert set(row["fields"]) == set(FIELDS)
        assert row["human_override"] is False
        assert row["direct_trade_instruction"] is False
        assert row["decision_cutoff_hkt"] == "17:00:00"
        assert row["decision_cutoff_utc"].endswith("T09:00:00Z")


def test_monthly_rows_use_only_documents_available_before_cutoff_and_within_age():
    table = _load("data_sources/monthly_signal_table_v1.json")
    reference = _load("annotations/provisional_reference_v1.json")
    documents = sorted(
        reference["documents"],
        key=lambda item: (item["source"]["available_at_utc"], item["document_id"]),
    )
    for row in table["rows"]:
        cutoff = datetime.fromisoformat(
            row["decision_cutoff_utc"].replace("Z", "+00:00")
        )
        expected_ids = []
        for document in documents:
            available = datetime.fromisoformat(
                document["source"]["available_at_utc"].replace("Z", "+00:00")
            )
            age = cutoff - available
            if timedelta(0) <= age <= timedelta(days=120):
                expected_ids.append(document["document_id"])
        assert row["source_document_ids"] == expected_ids
        assert row["document_count"] == len(expected_ids)
        assert row["staleness_days_max"] <= 120


def test_monthly_aggregation_counts_and_overlay_eligibility_reconcile():
    table = _load("data_sources/monthly_signal_table_v1.json")
    reference = _load("annotations/provisional_reference_v1.json")
    by_id = {item["document_id"]: item for item in reference["documents"]}
    for row in table["rows"]:
        docs = [by_id[document_id] for document_id in row["source_document_ids"]]
        directional_support = False
        for field in FIELDS:
            labels = [document["fields"][field]["label"] for document in docs]
            aggregated = row["fields"][field]
            assert sum(aggregated["label_counts"].values()) == len(docs)
            non_abstain = [
                label for label in labels if label not in {"unclear", "not_mentioned"}
            ]
            assert aggregated["support_count"] == len(non_abstain)
            if (
                field in DIRECTION_FIELDS
                and aggregated["status"] == "directional"
                and aggregated["support_count"] >= 2
            ):
                directional_support = True
        assert row["overlay_eligible"] == (
            len(docs) >= 2 and directional_support
        )


def test_monthly_signal_generation_is_deterministic():
    reference = _load("annotations/provisional_reference_v1.json")
    config = _load("configs/monthly_signal_v1.json")
    persisted = _load("data_sources/monthly_signal_table_v1.json")
    rebuilt = build_monthly_signals(reference, config)
    assert rebuilt["rows"] == persisted["rows"]
    assert rebuilt["summary"] == persisted["summary"]


def test_day11_log_records_point_in_time_scope():
    log = (PROJECT_ROOT / "logs" / "PROJECT_LOG.md").read_text(encoding="utf-8")
    assert "## Day 11 — 2026-12-11" in log
    assert "Day 12 唯一动作" in log
    assert "2026-12-14" in log
    assert "17:00 HKT" in log
    assert "不调用真实模型" in log or "Do not call a real model" in log

