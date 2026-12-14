"""Deterministic signal-to-asset mapping and bounded overlay requests."""

from __future__ import annotations

from collections import defaultdict
from typing import Any


ASSETS = ("SPY", "VEA", "EEM", "IEF", "LQD", "GLD", "DBC", "BIL")
MAPPING_FIELDS = (
    "market_stance",
    "inflation_focus",
    "rate_direction",
    "risk_appetite",
)


def _rounded(value: float) -> float:
    return round(float(value), 10)


def _allocate_side(raw: dict[str, float], total_abs: float, cap: float) -> dict[str, float]:
    positive_raw = {asset: value for asset, value in raw.items() if value > 0}
    magnitude = sum(positive_raw.values())
    if magnitude == 0:
        return {}
    allocations = {asset: 0.0 for asset in positive_raw}
    remaining = total_abs
    remaining_assets = set(positive_raw)
    while remaining > 1e-12 and remaining_assets:
        weight_sum = sum(positive_raw[asset] for asset in remaining_assets)
        desired = {
            asset: remaining * positive_raw[asset] / weight_sum
            for asset in remaining_assets
        }
        capped = [asset for asset, value in desired.items() if value > cap + 1e-12]
        if not capped:
            for asset, value in desired.items():
                allocations[asset] += value
            remaining = 0.0
            break
        for asset in capped:
            room = cap - allocations[asset]
            if room > 0:
                allocations[asset] += room
                remaining -= room
            remaining_assets.remove(asset)
    if remaining > 1e-9:
        raise ValueError("Per-asset cap cannot accommodate the requested overlay side.")
    return allocations


def _capped_deltas(raw: dict[str, float], target_gross: float, cap: float) -> dict[str, float]:
    side_total = target_gross / 2
    positives = _allocate_side(raw, side_total, cap)
    negatives = _allocate_side(
        {asset: -value for asset, value in raw.items() if value < 0},
        side_total,
        cap,
    )
    deltas = {asset: 0.0 for asset in ASSETS}
    for asset, value in positives.items():
        deltas[asset] += value
    for asset, value in negatives.items():
        deltas[asset] -= value
    return {asset: _rounded(value) for asset, value in deltas.items()}


def build_overlay_requests(
    monthly_table: dict[str, Any],
    mapping: dict[str, Any],
    baseline_weights: dict[str, float],
) -> dict[str, Any]:
    if set(baseline_weights) != set(ASSETS):
        raise ValueError("Baseline weights do not match the frozen asset universe.")
    if abs(sum(baseline_weights.values()) - 1) > 1e-9:
        raise ValueError("Baseline weights must sum to one.")

    requests = []
    for row in monthly_table["rows"]:
        if not row["overlay_eligible"]:
            continue

        horizon_label = row["fields"]["horizon"]["label"]
        horizon_scale = mapping["horizon_scale"][horizon_label]
        raw_scores = defaultdict(float)
        contributions = []
        directional_fields = 0
        for field in MAPPING_FIELDS:
            field_signal = row["fields"][field]
            if (
                field_signal["status"] != "directional"
                or field_signal["support_count"]
                < mapping["minimum_support_for_direction"]
            ):
                continue
            directional_fields += 1
            label = field_signal["label"]
            vector = mapping["vectors"][field].get(label, {})
            multiplier = mapping["field_weights"][field] * horizon_scale
            for asset, score in vector.items():
                raw_scores[asset] += score * multiplier
            contributions.append(
                {
                    "field": field,
                    "label": label,
                    "support_count": field_signal["support_count"],
                    "field_weight": mapping["field_weights"][field],
                    "horizon_scale": horizon_scale,
                }
            )

        raw = {asset: _rounded(raw_scores.get(asset, 0.0)) for asset in ASSETS}
        total_raw = sum(abs(value) for value in raw.values())
        if total_raw == 0 or directional_fields == 0:
            deltas = {asset: 0.0 for asset in ASSETS}
            scheduled_gross_bps = 0
            target_gross_bps = 0
            request_status = "no_change"
        else:
            scheduled_gross_bps = mapping["gross_overlay_bps_by_directional_field_count"][
                str(min(4, directional_fields))
            ]
            positive_count = sum(value > 0 for value in raw.values())
            negative_count = sum(value < 0 for value in raw.values())
            cap = mapping["per_asset_overlay_abs_max"]
            max_feasible = 2 * cap * min(positive_count, negative_count)
            target_gross = min(scheduled_gross_bps / 10_000, max_feasible)
            if target_gross < 0.03 - 1e-12:
                raise ValueError(
                    f"{row['decision_date']} cannot satisfy both 3% gross and the per-asset cap."
                )
            target_gross_bps = int(round(target_gross * 10_000))
            deltas = _capped_deltas(raw, target_gross, cap)
            delta_sum = sum(deltas.values())
            deltas["BIL"] = _rounded(deltas["BIL"] - delta_sum)
            request_status = "active"

        resulting_weights = {
            asset: _rounded(baseline_weights[asset] + deltas[asset])
            for asset in ASSETS
        }
        gross_overlay = _rounded(sum(abs(value) for value in deltas.values()))
        if request_status == "active":
            if not 0.03 <= gross_overlay <= 0.05:
                raise ValueError(f"{row['decision_date']} gross overlay outside 3%-5%.")
            if abs(sum(deltas.values())) > 1e-9:
                raise ValueError(f"{row['decision_date']} deltas do not sum to zero.")
            if min(resulting_weights.values()) < -1e-12:
                raise ValueError(f"{row['decision_date']} creates a short position.")
            if max(abs(value) for value in deltas.values()) > (
                mapping["per_asset_overlay_abs_max"] + 1e-9
            ):
                raise ValueError(f"{row['decision_date']} breaches the per-asset cap.")

        requests.append(
            {
                "decision_date": row["decision_date"],
                "decision_cutoff_utc": row["decision_cutoff_utc"],
                "baseline_strategy": mapping["baseline_strategy"],
                "mapping_version": mapping["version"],
                "source_document_ids": row["source_document_ids"],
                "source_signal_reference_status": row["reference_status"],
                "directional_field_count": directional_fields,
                "field_contributions": contributions,
                "horizon_label": horizon_label,
                "horizon_scale": horizon_scale,
                "raw_asset_scores": raw,
                "scheduled_gross_bps": scheduled_gross_bps,
                "target_gross_bps": target_gross_bps,
                "asset_deltas": deltas,
                "gross_overlay": gross_overlay,
                "baseline_weights": {asset: _rounded(baseline_weights[asset]) for asset in ASSETS},
                "resulting_weights": resulting_weights,
                "request_status": request_status,
                "human_override": False,
                "direct_trade_instruction": False,
            }
        )

    return {
        "schema_version": "overlay-request-table-v1",
        "generated_for": "2026-12-14",
        "status": "overlay_requests_frozen_before_market_results",
        "baseline_strategy": mapping["baseline_strategy"],
        "mapping_version": mapping["version"],
        "mapping_status": mapping["status"],
        "source_monthly_signal_status": monthly_table["status"],
        "human_reviewed": monthly_table["human_reviewed"],
        "independent_of_baseline": monthly_table["independent_of_baseline"],
        "summary": {
            "eligible_months": len(requests),
            "active_requests": sum(item["request_status"] == "active" for item in requests),
            "no_change_requests": sum(
                item["request_status"] == "no_change" for item in requests
            ),
            "minimum_active_gross_overlay": min(
                (
                    item["gross_overlay"]
                    for item in requests
                    if item["request_status"] == "active"
                ),
                default=0.0,
            ),
            "maximum_active_gross_overlay": max(
                (
                    item["gross_overlay"]
                    for item in requests
                    if item["request_status"] == "active"
                ),
                default=0.0,
            )
        },
        "requests": requests,
    }

