"""Point-in-time monthly aggregation over provisional document labels."""

from __future__ import annotations

import calendar
from collections import Counter
from datetime import date, datetime, time, timedelta, timezone
from typing import Any
from zoneinfo import ZoneInfo


HKT = ZoneInfo("Asia/Hong_Kong")
FIELDS = (
    "market_stance",
    "inflation_focus",
    "rate_direction",
    "risk_appetite",
    "horizon",
)
DIRECTION_FIELDS = {
    "market_stance",
    "inflation_focus",
    "rate_direction",
    "risk_appetite",
}


def _month_end(year: int, month: int) -> date:
    return date(year, month, calendar.monthrange(year, month)[1])


def _next_month(year: int, month: int) -> tuple[int, int]:
    return (year + 1, 1) if month == 12 else (year, month + 1)


def _month_sequence(start: date, end: date) -> list[date]:
    months = []
    year, month = start.year, start.month
    while (year, month) <= (end.year, end.month):
        months.append(_month_end(year, month))
        year, month = _next_month(year, month)
    return months


def _aggregate_field(
    documents: list[dict[str, Any]],
    field: str,
    config: dict[str, Any],
) -> dict[str, Any]:
    labels = [item["fields"][field]["label"] for item in documents]
    counts = Counter(labels)
    abstentions = set(config["abstention_labels"])
    directional = [label for label in labels if label not in abstentions]
    unique_directional = sorted(set(directional))
    if not directional:
        label = config["missing_signal_default"]
        support_count = 0
        status = "abstain"
    elif len(unique_directional) == 1:
        label = unique_directional[0]
        support_count = len(directional)
        status = "mixed" if label == config["mixed_label"] else "directional"
    else:
        label = config["mixed_label"]
        support_count = len(directional)
        status = "mixed"

    max_direction_share = (
        max(counts[direction] for direction in unique_directional) / len(directional)
        if directional
        else 0.0
    )
    return {
        "label": label,
        "support_count": support_count,
        "coverage": round(len(directional) / len(documents), 4) if documents else 0.0,
        "dispersion": round(1 - max_direction_share, 4) if directional else 0.0,
        "status": status,
        "label_counts": dict(sorted(counts.items())),
    }


def build_monthly_signals(
    reference: dict[str, Any],
    config: dict[str, Any],
) -> dict[str, Any]:
    documents = sorted(
        reference["documents"],
        key=lambda item: (item["source"]["available_at_utc"], item["document_id"]),
    )
    if not documents:
        raise ValueError("Reference contains no documents.")
    first_available = datetime.fromisoformat(
        documents[0]["source"]["available_at_utc"].replace("Z", "+00:00")
    )
    last_available = datetime.fromisoformat(
        documents[-1]["source"]["available_at_utc"].replace("Z", "+00:00")
    )
    decision_dates = _month_sequence(first_available.date(), last_available.date())
    cutoff_time = time.fromisoformat(config["decision_cutoff_hkt"])
    max_age_days = int(config["max_document_age_days"])

    rows = []
    for decision_date in decision_dates:
        cutoff_hkt = datetime.combine(decision_date, cutoff_time, tzinfo=HKT)
        cutoff_utc = cutoff_hkt.astimezone(timezone.utc)
        eligible = []
        for document in documents:
            available = datetime.fromisoformat(
                document["source"]["available_at_utc"].replace("Z", "+00:00")
            )
            age = cutoff_utc - available
            if timedelta(0) <= age <= timedelta(days=max_age_days):
                eligible.append(
                    {
                        **document,
                        "age_days": age.days,
                    }
                )

        field_values = {
            field: _aggregate_field(eligible, field, config)
            if eligible
            else {
                "label": config["missing_signal_default"],
                "support_count": 0,
                "coverage": 0.0,
                "dispersion": 0.0,
                "status": "abstain",
                "label_counts": {},
            }
            for field in FIELDS
        }
        directional_support = any(
            field_values[field]["status"] == "directional"
            and field_values[field]["support_count"]
            >= config["minimum_support_for_direction"]
            for field in DIRECTION_FIELDS
        )
        overlay_eligible = (
            len(eligible) >= config["minimum_documents_for_overlay"]
            and directional_support
            if config["overlay_requires_directional_field"]
            else len(eligible) >= config["minimum_documents_for_overlay"]
        )
        latest_available = max(
            (
                datetime.fromisoformat(
                    item["source"]["available_at_utc"].replace("Z", "+00:00")
                )
                for item in eligible
            ),
            default=cutoff_utc,
        )
        rows.append(
            {
                "decision_date": decision_date.isoformat(),
                "decision_cutoff_hkt": config["decision_cutoff_hkt"],
                "decision_cutoff_utc": cutoff_utc.isoformat().replace("+00:00", "Z"),
                "available_at_utc": latest_available.isoformat().replace("+00:00", "Z"),
                "source_document_ids": [item["document_id"] for item in eligible],
                "document_count": len(eligible),
                "fields": field_values,
                "overlay_eligible": overlay_eligible,
                "human_override": config["human_override_default"],
                "direct_trade_instruction": False,
                "staleness_days_max": max(
                    (item["age_days"] for item in eligible), default=0
                ),
                "aggregation_rule": config["aggregation_rule"],
                "reference_status": reference["status"],
            }
        )

    return {
        "schema_version": "monthly-signal-table-v1",
        "generated_for": "2026-12-11",
        "status": "provisional_reference_monthly_signals",
        "reference_status": reference["status"],
        "human_reviewed": reference["human_reviewed"],
        "baseline_visible": reference["baseline_visible"],
        "independent_of_baseline": reference["independent_of_baseline"],
        "config": {
            "decision_cutoff_hkt": config["decision_cutoff_hkt"],
            "max_document_age_days": config["max_document_age_days"],
            "minimum_documents_for_overlay": config["minimum_documents_for_overlay"],
            "minimum_support_for_direction": config["minimum_support_for_direction"],
            "aggregation_rule": config["aggregation_rule"],
            "missing_signal_default": config["missing_signal_default"],
        },
        "summary": {
            "rows": len(rows),
            "rows_with_documents": sum(row["document_count"] > 0 for row in rows),
            "overlay_eligible_months": sum(row["overlay_eligible"] for row in rows),
            "maximum_documents_in_window": max(
                (row["document_count"] for row in rows), default=0
            ),
            "zero_document_months": sum(row["document_count"] == 0 for row in rows),
        },
        "rows": rows,
    }

