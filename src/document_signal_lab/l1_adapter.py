"""Adapter from frozen overlay requests to the existing L1 simulation engine."""

from __future__ import annotations

import importlib
import json
import sys
from pathlib import Path
from typing import Any

import pandas as pd


METRIC_FIELDS = (
    "cagr",
    "annual_volatility",
    "sharpe",
    "max_drawdown",
    "average_turnover",
    "total_cost",
)


def _l1_components(root: Path) -> dict[str, Any]:
    source = str(root / "src")
    if source not in sys.path:
        sys.path.insert(0, source)
    return {
        "data": importlib.import_module("l1.data"),
        "backtest": importlib.import_module("l1.backtest"),
        "attribution": importlib.import_module("l1.attribution"),
    }


def application_month(decision_date: str) -> pd.Timestamp:
    return pd.Timestamp(decision_date) + pd.offsets.MonthEnd(1)


def run_l1_backtest(
    l1_root: str | Path,
    overlay_table: dict[str, Any],
    mapping: dict[str, Any],
) -> dict[str, Any]:
    root = Path(l1_root)
    components = _l1_components(root)
    l1_data = components["data"]
    l1_backtest = components["backtest"]
    l1_attribution = components["attribution"]

    policy = json.loads((root / "configs" / "policy_v1.json").read_text(encoding="utf-8"))
    expected_results = json.loads(
        (root / "assets" / "data" / "results.json").read_text(encoding="utf-8")
    )
    tickers = list(policy["tickers"])
    policy_weights = policy["policy_weights"]
    cost_bps = float(policy["transaction_cost_bps"])
    raw = l1_data.load_prices(root / "data" / "public_prices.csv")
    monthly_prices, full_returns = l1_backtest.make_research_frame(
        raw,
        tickers,
        evaluation_start=policy["evaluation_start"],
    )

    full_baseline_targets = pd.DataFrame(
        [policy_weights] * len(full_returns),
        index=full_returns.index,
        columns=tickers,
        dtype=float,
    )
    full_baseline_history, _ = l1_backtest.simulate(
        full_returns,
        full_baseline_targets,
        cost_bps,
    )
    full_baseline_metrics = l1_backtest.summarize(full_baseline_history, "L1 SAA")
    expected_metrics = expected_results["metrics"]["L1 SAA"]
    engine_metric_differences = {
        field: round(float(full_baseline_metrics[field]) - float(expected_metrics[field]), 10)
        for field in METRIC_FIELDS
    }
    if any(abs(value) > 1e-8 for value in engine_metric_differences.values()):
        raise ValueError(f"L1 SAA reproduction does not reconcile: {engine_metric_differences}")

    requests = overlay_table["requests"]
    window_start = min(application_month(item["decision_date"]) for item in requests)
    returns = full_returns.loc[window_start:]
    if returns.empty:
        raise ValueError("No L1 monthly returns overlap the overlay request window.")

    active_by_application_date = {
        application_month(item["decision_date"]): item
        for item in requests
        if item["request_status"] == "active"
    }
    baseline_targets = pd.DataFrame(
        [policy_weights] * len(returns),
        index=returns.index,
        columns=tickers,
        dtype=float,
    )
    overlay_targets = baseline_targets.copy()
    applied_requests = []
    for date in overlay_targets.index:
        request = active_by_application_date.get(date)
        if request is None:
            continue
        weights = pd.Series(request["resulting_weights"]).reindex(tickers)
        if weights.isna().any() or abs(float(weights.sum()) - 1) > 1e-8:
            raise ValueError(f"Invalid resulting weights for {date.date()}.")
        overlay_targets.loc[date, tickers] = weights.to_numpy()
        applied_requests.append(
            {
                "decision_date": request["decision_date"],
                "application_date": date.date().isoformat(),
                "gross_overlay": request["gross_overlay"],
            }
        )

    strategies = {
        "L1 SAA": baseline_targets,
        "Document Overlay": overlay_targets,
    }
    histories = {}
    contribution_frames = {}
    metrics = {}
    attribution_summaries = {}
    contribution_groups = {}
    for name, targets in strategies.items():
        history, contributions = l1_backtest.simulate(returns, targets, cost_bps)
        histories[name] = history
        contribution_frames[name] = contributions
        metrics[name] = l1_backtest.summarize(history, name)
        annual_contribution = contributions.mean() * 12
        attribution_summaries[name] = l1_attribution.reconcile_attribution(
            history,
            annual_contribution,
            metrics[name]["cagr"],
        )
        contribution_groups[name] = l1_attribution.group_contributions(
            annual_contribution
        )

    baseline_history = histories["L1 SAA"]
    overlay_history = histories["Document Overlay"]
    monthly_rows = []
    for date in returns.index:
        request = active_by_application_date.get(date)
        monthly_rows.append(
            {
                "date": date.date().isoformat(),
                "baseline_net_return": round(float(baseline_history.loc[date, "net_return"]), 10),
                "overlay_net_return": round(float(overlay_history.loc[date, "net_return"]), 10),
                "incremental_return": round(
                    float(overlay_history.loc[date, "net_return"] - baseline_history.loc[date, "net_return"]),
                    10,
                ),
                "baseline_cost": round(float(baseline_history.loc[date, "cost"]), 10),
                "overlay_cost": round(float(overlay_history.loc[date, "cost"]), 10),
                "baseline_turnover": round(float(baseline_history.loc[date, "turnover"]), 10),
                "overlay_turnover": round(float(overlay_history.loc[date, "turnover"]), 10),
                "active_overlay_applied": request is not None,
                "source_decision_date": request["decision_date"] if request else None,
                "gross_overlay": request["gross_overlay"] if request else 0.0,
            }
        )

    applied_dates = {item["application_date"] for item in applied_requests}
    unapplied_active = [
        item["decision_date"]
        for item in requests
        if item["request_status"] == "active"
        and application_month(item["decision_date"]).date().isoformat() not in applied_dates
    ]
    increments = {
        "cagr": round(
            float(metrics["Document Overlay"]["cagr"] - metrics["L1 SAA"]["cagr"]),
            6,
        ),
        "annual_volatility": round(
            float(
                metrics["Document Overlay"]["annual_volatility"]
                - metrics["L1 SAA"]["annual_volatility"]
            ),
            6,
        ),
        "sharpe": round(
            float(metrics["Document Overlay"]["sharpe"] - metrics["L1 SAA"]["sharpe"]),
            6,
        ),
        "max_drawdown": round(
            float(
                metrics["Document Overlay"]["max_drawdown"]
                - metrics["L1 SAA"]["max_drawdown"]
            ),
            6,
        ),
        "total_cost": round(
            float(metrics["Document Overlay"]["total_cost"] - metrics["L1 SAA"]["total_cost"]),
            6,
        ),
    }
    return {
        "schema_version": "l1-overlay-backtest-v1",
        "generated_for": "2026-12-15",
        "status": "paper_backtest_complete",
        "classification": "public_price_derived_paper_portfolio_not_live_pnl",
        "base_currency": policy["base_currency"],
        "evaluation": {
            "start": str(returns.index.min().date()),
            "end": str(returns.index.max().date()),
            "months": len(returns),
            "application_timing": "Decision at month-end; resulting weights apply to the following monthly return.",
            "entry_cost_treatment": "Both strategies start at policy weights with zero initial entry cost; subsequent monthly turnover is charged.",
        },
        "engine": {
            "l1_project": str(root),
            "result_contract": expected_results["contract_version"],
            "cost_bps": cost_bps,
            "full_sample_saa_metrics": {
                field: full_baseline_metrics[field] for field in METRIC_FIELDS
            },
            "full_sample_metric_differences_vs_l1_results": engine_metric_differences,
            "l1_saa_reproduced": True,
        },
        "mapping": {
            "version": mapping["version"],
            "status": mapping["status"],
        },
        "summary": {
            "eligible_requests": len(requests),
            "active_requests_in_evaluation": len(applied_requests),
            "no_change_requests_in_evaluation": sum(
                item["request_status"] == "no_change"
                and application_month(item["decision_date"]) in returns.index
                for item in requests
            ),
            "active_requests_after_market_data": len(unapplied_active),
            "active_requests_unapplied": unapplied_active,
        },
        "metrics": metrics,
        "increments_overlay_minus_baseline": increments,
        "attribution_summary": attribution_summaries,
        "contribution_groups": contribution_groups,
        "applied_requests": applied_requests,
        "monthly": monthly_rows,
        "limitations": [
            "Short 13-month window with only seven active overlay applications.",
            "No statistical significance or live-capital claim.",
            "No market impact, taxes, financing, security lending or intraday execution.",
            "Reference labels are provisional and non-independent.",
        ],
    }

