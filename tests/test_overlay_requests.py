from __future__ import annotations

import hashlib
import json
from pathlib import Path

from jsonschema import Draft202012Validator

from document_signal_lab.contracts import PROJECT_ROOT
from document_signal_lab.overlay import ASSETS, build_overlay_requests


def _load(relative: str) -> dict:
    return json.loads((PROJECT_ROOT / relative).read_text(encoding="utf-8"))


def _sha(relative: str) -> str:
    return hashlib.sha256((PROJECT_ROOT / relative).read_bytes()).hexdigest()


def _policy_weights() -> dict[str, float]:
    integration = _load("configs/l1_integration.json")
    root = Path(integration["l1_project_root"])
    policy = json.loads((root / integration["l1_policy_file"]).read_text(encoding="utf-8"))
    return policy["policy_weights"]


def test_overlay_schema_provenance_and_frozen_status():
    schema = _load("schemas/overlay_requests.schema.json")
    requests = _load("data_sources/overlay_requests_v1.json")
    mapping = _load("configs/signal_asset_map_v1.json")
    Draft202012Validator.check_schema(schema)
    Draft202012Validator(schema).validate(requests)
    assert mapping["status"] == "frozen_before_market_results"
    assert requests["mapping_status"] == "frozen_before_market_results"
    assert requests["human_reviewed"] is False
    assert requests["independent_of_baseline"] is False
    assert requests["monthly_signal_sha256"] == _sha(
        "data_sources/monthly_signal_table_v1.json"
    )
    assert requests["mapping_sha256"] == _sha("configs/signal_asset_map_v1.json")


def test_overlay_requests_include_only_eligible_months():
    monthly = _load("data_sources/monthly_signal_table_v1.json")
    overlay = _load("data_sources/overlay_requests_v1.json")
    expected = [
        row["decision_date"]
        for row in monthly["rows"]
        if row["overlay_eligible"]
    ]
    actual = [row["decision_date"] for row in overlay["requests"]]
    assert actual == expected
    assert len(actual) == 13
    assert overlay["summary"]["active_requests"] == 9
    assert overlay["summary"]["no_change_requests"] == 4


def test_active_overlay_requests_are_bounded_and_fully_invested():
    overlay = _load("data_sources/overlay_requests_v1.json")
    baseline = _policy_weights()
    for request in overlay["requests"]:
        assert set(request["asset_deltas"]) == set(ASSETS)
        assert set(request["baseline_weights"]) == set(ASSETS)
        assert set(request["resulting_weights"]) == set(ASSETS)
        assert sum(request["baseline_weights"].values()) == 1.0
        assert abs(sum(request["asset_deltas"].values())) < 1e-9
        assert abs(sum(request["resulting_weights"].values()) - 1.0) < 1e-8
        assert min(request["resulting_weights"].values()) >= -1e-12
        assert max(abs(value) for value in request["asset_deltas"].values()) <= (
            0.02 + 1e-9
        )
        assert request["human_override"] is False
        assert request["direct_trade_instruction"] is False
        for asset in ASSETS:
            assert request["baseline_weights"][asset] == round(baseline[asset], 10)
        if request["request_status"] == "active":
            assert 0.03 <= request["gross_overlay"] <= 0.05
            assert request["target_gross_bps"] in {300, 400, 500}
        else:
            assert request["gross_overlay"] == 0.0
            assert request["target_gross_bps"] == 0
            assert all(value == 0 for value in request["asset_deltas"].values())


def test_per_asset_cap_can_reduce_scheduled_overlay_but_not_breach_floor():
    overlay = _load("data_sources/overlay_requests_v1.json")
    january = next(
        row for row in overlay["requests"] if row["decision_date"] == "2026-01-31"
    )
    assert january["scheduled_gross_bps"] == 500
    assert january["target_gross_bps"] == 400
    assert january["gross_overlay"] == 0.04
    assert max(abs(value) for value in january["asset_deltas"].values()) == 0.02


def test_overlay_generation_is_deterministic():
    monthly = _load("data_sources/monthly_signal_table_v1.json")
    mapping = _load("configs/signal_asset_map_v1.json")
    persisted = _load("data_sources/overlay_requests_v1.json")
    rebuilt = build_overlay_requests(monthly, mapping, _policy_weights())
    assert rebuilt["summary"] == persisted["summary"]
    assert rebuilt["requests"] == persisted["requests"]


def test_no_backtest_or_price_processing_is_present():
    source_files = {
        path.name for path in (PROJECT_ROOT / "src" / "document_signal_lab").glob("*.py")
    }
    assert "overlay.py" in source_files
    assert "backtest.py" not in source_files
    overlay = _load("data_sources/overlay_requests_v1.json")
    assert "return" not in overlay["status"]
    assert all("pnl" not in item for item in overlay["requests"])


def test_day12_log_records_mapping_only_scope():
    log = (PROJECT_ROOT / "logs" / "PROJECT_LOG.md").read_text(encoding="utf-8")
    assert "## Day 12 — 2026-12-14" in log
    assert "Day 13 唯一动作" in log
    assert "2026-12-15" in log
    assert "3%-5%" in log
    assert "不调用真实模型" in log or "Do not call a real model" in log

