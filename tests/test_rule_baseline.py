from __future__ import annotations

import hashlib
import json

from jsonschema import Draft202012Validator

from document_signal_lab.contracts import PROJECT_ROOT
from document_signal_lab.rules import TOPIC_FIELDS, build_baseline


FIELD_LABELS = {
    "market_stance": {"risk_on", "neutral", "risk_off", "mixed", "unclear", "not_mentioned"},
    "inflation_focus": {
        "above_target",
        "near_target",
        "below_target",
        "mixed",
        "unclear",
        "not_mentioned",
    },
    "rate_direction": {
        "easing",
        "hold",
        "tightening",
        "mixed",
        "unclear",
        "not_mentioned",
    },
    "risk_appetite": {
        "increase",
        "maintain",
        "reduce",
        "mixed",
        "unclear",
        "not_mentioned",
    },
    "horizon": {
        "0_3_months",
        "3_12_months",
        "over_12_months",
        "mixed",
        "unclear",
        "not_mentioned",
    },
}


def _load(relative: str) -> dict:
    return json.loads((PROJECT_ROOT / relative).read_text(encoding="utf-8"))


def _sha(relative: str) -> str:
    return hashlib.sha256((PROJECT_ROOT / relative).read_bytes()).hexdigest()


def test_rule_baseline_schema_and_scope():
    schema = _load("schemas/deterministic_baseline.schema.json")
    baseline = _load("data_sources/deterministic_baseline_v1.json")
    Draft202012Validator.check_schema(schema)
    Draft202012Validator(schema).validate(baseline)
    assert baseline["status"] == "baseline_complete_unreviewed"
    assert baseline["llm_used"] is False
    assert baseline["human_reference_available"] is False
    assert baseline["direct_trade_instruction"] is False


def test_rule_baseline_has_one_record_per_document_field():
    baseline = _load("data_sources/deterministic_baseline_v1.json")
    records = baseline["records"]
    assert len(records) == 80
    assert len({(item["document_id"], item["field"]) for item in records}) == 80
    assert all(item["field"] in TOPIC_FIELDS for item in records)
    assert all(item["label"] in FIELD_LABELS[item["field"]] for item in records)
    assert all(item["classification_status"] == "baseline_only_unreviewed" for item in records)
    assert all(item["direct_trade_instruction"] is False for item in records)


def test_rule_baseline_evidence_points_to_catalog_excerpts():
    baseline = _load("data_sources/deterministic_baseline_v1.json")
    catalog = _load("data_sources/evidence_catalog.json")
    by_id = {item["excerpt_id"]: item for item in catalog["excerpts"]}
    for record in baseline["records"]:
        assert record["topic_excerpt_count"] >= len(record["evidence"])
        for evidence in record["evidence"]:
            source = by_id[evidence["excerpt_id"]]
            assert source["document_id"] == record["document_id"]
            assert source["locator"] == evidence["locator"]
            assert source["quote_sha256"] == evidence["quote_sha256"]


def test_rule_baseline_provenance_and_reproducibility():
    baseline = _load("data_sources/deterministic_baseline_v1.json")
    catalog = _load("data_sources/evidence_catalog.json")
    config = _load("configs/rule_table_v1.json")
    assert baseline["rule_config_sha256"] == _sha("configs/rule_table_v1.json")
    assert baseline["evidence_catalog_sha256"] == _sha("data_sources/evidence_catalog.json")
    rebuilt = build_baseline(
        catalog,
        config,
        baseline["evidence_catalog_sha256"],
        baseline["rule_config_sha256"],
    )
    assert rebuilt["records"] == baseline["records"]


def test_rule_baseline_preserves_abstention_results():
    baseline = _load("data_sources/deterministic_baseline_v1.json")
    actual_unclear = sum(item["label"] == "unclear" for item in baseline["records"])
    actual_not_mentioned = sum(
        item["label"] == "not_mentioned" for item in baseline["records"]
    )
    assert baseline["summary"]["unclear_count"] == actual_unclear
    assert baseline["summary"]["not_mentioned_count"] == actual_not_mentioned
    assert actual_unclear + actual_not_mentioned >= 60


def test_rule_baseline_does_not_contain_llm_or_backtest_code():
    source_files = {
        path.name for path in (PROJECT_ROOT / "src" / "document_signal_lab").glob("*.py")
    }
    assert "rules.py" in source_files
    assert "llm.py" not in source_files
    assert "overlay.py" not in source_files
    assert "backtest.py" not in source_files


def test_day5_log_records_constrained_scope():
    log = (PROJECT_ROOT / "logs" / "PROJECT_LOG.md").read_text(encoding="utf-8")
    assert "## Day 5 — 2026-12-03" in log
    assert "Day 6 唯一动作" in log
    assert "2026-12-04" in log
    assert "不调用 LLM" in log or "Do not call an LLM" in log

