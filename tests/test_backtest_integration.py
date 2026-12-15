from __future__ import annotations

import hashlib
import json
from datetime import datetime

from jsonschema import Draft202012Validator

from document_signal_lab.contracts import PROJECT_ROOT


def _load(relative: str) -> dict:
    return json.loads((PROJECT_ROOT / relative).read_text(encoding="utf-8"))


def _sha(relative: str) -> str:
    return hashlib.sha256((PROJECT_ROOT / relative).read_bytes()).hexdigest()


def test_backtest_schema_and_engine_reproduction():
    schema = _load("schemas/backtest_integration.schema.json")
    backtest = _load("data_sources/backtest_integration_v1.json")
    Draft202012Validator(schema).validate(backtest)
    assert backtest["engine"]["result_contract"] == "cairn-results-v4"
    assert backtest["engine"]["cost_bps"] == 10
    assert backtest["engine"]["l1_saa_reproduced"] is True
    assert all(
        abs(value) <= 1e-8
        for value in backtest["engine"][
            "full_sample_metric_differences_vs_l1_results"
        ].values()
    )


def test_backtest_dates_requests_and_application_timing():
    backtest = _load("data_sources/backtest_integration_v1.json")
    assert backtest["evaluation"]["start"] == "2025-10-31"
    assert backtest["evaluation"]["end"] == "2026-10-31"
    assert backtest["evaluation"]["months"] == 13
    assert backtest["summary"]["active_requests_in_evaluation"] == 7
    assert backtest["summary"]["no_change_requests_in_evaluation"] == 4
    assert backtest["summary"]["active_requests_after_market_data"] == 2
    for applied in backtest["applied_requests"]:
        decision = datetime.strptime(applied["decision_date"], "%Y-%m-%d")
        application = datetime.strptime(applied["application_date"], "%Y-%m-%d")
        assert (application.year, application.month) != (decision.year, decision.month)
        assert application > decision


def test_monthly_returns_costs_and_metrics_reconcile():
    backtest = _load("data_sources/backtest_integration_v1.json")
    monthly = backtest["monthly"]
    assert len(monthly) == 13
    assert len({item["date"] for item in monthly}) == 13
    for item in monthly:
        baseline_nav_factor = 1 + item["baseline_net_return"]
        overlay_nav_factor = 1 + item["overlay_net_return"]
        assert baseline_nav_factor > 0
        assert overlay_nav_factor > 0
        assert abs(
            item["incremental_return"]
            - (item["overlay_net_return"] - item["baseline_net_return"])
        ) <= 1e-10
        assert item["baseline_cost"] >= 0
        assert item["overlay_cost"] >= 0

    for name, cost_key in (
        ("L1 SAA", "baseline_cost"),
        ("Document Overlay", "overlay_cost"),
    ):
        expected_total_cost = round(sum(item[cost_key] for item in monthly), 4)
        assert backtest["metrics"][name]["total_cost"] == expected_total_cost
        assert backtest["attribution_summary"][name]["identity_error"] == 0.0


def test_increments_match_metrics():
    backtest = _load("data_sources/backtest_integration_v1.json")
    base = backtest["metrics"]["L1 SAA"]
    overlay = backtest["metrics"]["Document Overlay"]
    increments = backtest["increments_overlay_minus_baseline"]
    for field in ("cagr", "annual_volatility", "sharpe", "max_drawdown", "total_cost"):
        assert increments[field] == round(overlay[field] - base[field], 6)


def test_backtest_provenance_is_frozen_and_nonhuman():
    backtest = _load("data_sources/backtest_integration_v1.json")
    assert backtest["provenance"]["overlay_requests_sha256"] == _sha(
        "data_sources/overlay_requests_v1.json"
    )
    assert backtest["provenance"]["mapping_sha256"] == _sha(
        "configs/signal_asset_map_v1.json"
    )
    assert backtest["mapping"]["status"] == "frozen_before_market_results"
    assert "not_live_pnl" in backtest["classification"]


def test_day13_log_records_backtest_scope():
    log = (PROJECT_ROOT / "logs" / "PROJECT_LOG.md").read_text(encoding="utf-8")
    assert "## Day 13 — 2026-12-15" in log
    assert "Day 14 唯一动作" in log
    assert "2026-12-16" in log
    assert "10 bps" in log
    assert "不调用真实模型" in log or "Do not call a real model" in log

