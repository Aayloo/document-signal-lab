"""Evaluate the deterministic baseline against the provisional review batch."""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import Any


FIELD_LABELS = {
    "market_stance": ["risk_on", "neutral", "risk_off", "mixed", "unclear", "not_mentioned"],
    "inflation_focus": [
        "above_target",
        "near_target",
        "below_target",
        "mixed",
        "unclear",
        "not_mentioned",
    ],
    "rate_direction": [
        "easing",
        "hold",
        "tightening",
        "mixed",
        "unclear",
        "not_mentioned",
    ],
    "risk_appetite": [
        "increase",
        "maintain",
        "reduce",
        "mixed",
        "unclear",
        "not_mentioned",
    ],
    "horizon": [
        "0_3_months",
        "3_12_months",
        "over_12_months",
        "mixed",
        "unclear",
        "not_mentioned",
    ],
}
ABSTENTIONS = {"unclear", "not_mentioned"}
CONFIDENCE_LEVELS = ("high", "medium", "low")


def _is_abstention(label: str) -> bool:
    return label in ABSTENTIONS


def _error_category(baseline_label: str, reference_label: str) -> str:
    if baseline_label == reference_label:
        return "agreement"
    if _is_abstention(baseline_label) and not _is_abstention(reference_label):
        return "baseline_abstention_missed_reference_label"
    if not _is_abstention(baseline_label) and _is_abstention(reference_label):
        return "baseline_specific_label_against_reference_abstention"
    if _is_abstention(baseline_label) and _is_abstention(reference_label):
        return "abstention_state_mismatch"
    return "conflicting_specific_labels"


def _rate(numerator: int, denominator: int) -> float:
    return round(numerator / denominator, 4) if denominator else 0.0


def _cohen_kappa(pairs: list[tuple[str, str]]) -> float:
    if not pairs:
        return 0.0
    observed = sum(left == right for left, right in pairs) / len(pairs)
    left_counts = Counter(left for left, _ in pairs)
    right_counts = Counter(right for _, right in pairs)
    expected = sum(
        left_counts[label] * right_counts[label] for label in set(left_counts) | set(right_counts)
    ) / (len(pairs) ** 2)
    if expected == 1:
        return 1.0
    return round((observed - expected) / (1 - expected), 4)


def _confidence_summary(
    comparisons: list[dict[str, Any]],
    source: str,
) -> dict[str, dict[str, Any]]:
    output = {}
    for level in CONFIDENCE_LEVELS:
        selected = [item for item in comparisons if item[source] == level]
        agreed = sum(item["label_matches"] for item in selected)
        output[level] = {
            "n": len(selected),
            "agreement_count": agreed,
            "agreement_rate": _rate(agreed, len(selected)),
            "error_categories": dict(
                sorted(
                    Counter(
                        item["error_category"]
                        for item in selected
                        if not item["label_matches"]
                    ).items()
                )
            ),
        }
    return output


def evaluate(
    baseline: dict[str, Any],
    reference_batch: dict[str, Any],
    baseline_sha256: str,
    reference_batch_sha256: str,
) -> dict[str, Any]:
    reference_records: dict[tuple[str, str], dict[str, Any]] = {}
    for document in reference_batch["documents"]:
        for field, value in document["fields"].items():
            reference_records[(document["document_id"], field)] = value

    baseline_records = {
        (item["document_id"], item["field"]): item for item in baseline["records"]
    }
    missing = sorted(set(reference_records) - set(baseline_records))
    if missing:
        raise ValueError(f"Reference records missing from baseline: {missing}")

    comparisons = []
    field_pairs: dict[str, list[tuple[str, str]]] = defaultdict(list)
    confusion = {
        field: {
            baseline_label: {reference_label: 0 for reference_label in labels}
            for baseline_label in labels
        }
        for field, labels in FIELD_LABELS.items()
    }
    for key, reference in sorted(reference_records.items()):
        document_id, field = key
        machine = baseline_records[key]
        baseline_label = machine["label"]
        reference_label = reference["label"]
        matches = baseline_label == reference_label
        error_category = _error_category(baseline_label, reference_label)
        confusion[field][baseline_label][reference_label] += 1
        field_pairs[field].append((baseline_label, reference_label))
        comparisons.append(
            {
                "document_id": document_id,
                "field": field,
                "baseline_label": baseline_label,
                "reference_label": reference_label,
                "baseline_confidence": machine["confidence"],
                "reference_confidence": reference["confidence"],
                "label_matches": matches,
                "error_category": error_category,
                "baseline_rationale_code": machine["rationale_code"],
                "reference_rationale": reference["rationale"],
                "baseline_evidence": machine["evidence"],
                "reference_evidence": reference["evidence"],
            }
        )

    field_summary = {}
    for field in FIELD_LABELS:
        selected = [item for item in comparisons if item["field"] == field]
        agreed = sum(item["label_matches"] for item in selected)
        baseline_specific = sum(
            not _is_abstention(item["baseline_label"]) for item in selected
        )
        reference_specific = sum(
            not _is_abstention(item["reference_label"]) for item in selected
        )
        both_abstain = sum(
            _is_abstention(item["baseline_label"])
            and _is_abstention(item["reference_label"])
            for item in selected
        )
        field_summary[field] = {
            "n": len(selected),
            "agreement_count": agreed,
            "agreement_rate": _rate(agreed, len(selected)),
            "baseline_specific_count": baseline_specific,
            "reference_specific_count": reference_specific,
            "both_abstain_count": both_abstain,
            "cohen_kappa": _cohen_kappa(field_pairs[field]),
            "error_categories": dict(
                sorted(
                    Counter(
                        item["error_category"]
                        for item in selected
                        if not item["label_matches"]
                    ).items()
                )
            ),
        }

    total = len(comparisons)
    agreements = sum(item["label_matches"] for item in comparisons)
    error_categories = Counter(
        item["error_category"]
        for item in comparisons
        if not item["label_matches"]
    )
    return {
        "schema_version": "baseline-evaluation-v1",
        "generated_for": "2026-12-07",
        "status": "pilot_evaluation_complete",
        "metric_interpretation": "agreement_with_provisional_agent_assisted_reference_not_human_accuracy",
        "baseline_sha256": baseline_sha256,
        "reference_batch_sha256": reference_batch_sha256,
        "reference_provenance": {
            "review_mode": reference_batch["review_mode"],
            "human_reviewed": reference_batch["human_reviewed"],
            "baseline_visible": reference_batch["baseline_visible"],
            "independent_of_baseline": reference_batch["independent_of_baseline"],
            "status": reference_batch["status"],
        },
        "summary": {
            "documents": len(reference_batch["documents"]),
            "comparisons": total,
            "agreements": agreements,
            "agreement_rate": _rate(agreements, total),
            "macro_average_field_agreement": round(
                sum(item["agreement_rate"] for item in field_summary.values())
                / len(field_summary),
                4,
            ),
            "cohen_kappa": _cohen_kappa(
                [
                    (item["baseline_label"], item["reference_label"])
                    for item in comparisons
                ]
            ),
            "baseline_specific_count": sum(
                not _is_abstention(item["baseline_label"]) for item in comparisons
            ),
            "reference_specific_count": sum(
                not _is_abstention(item["reference_label"]) for item in comparisons
            ),
            "error_categories": dict(sorted(error_categories.items())),
        },
        "fields": field_summary,
        "confusion_matrices": confusion,
        "confidence_strata": {
            "reference": _confidence_summary(comparisons, "reference_confidence"),
            "baseline": _confidence_summary(comparisons, "baseline_confidence"),
        },
        "errors": [
            item for item in comparisons if not item["label_matches"]
        ],
        "comparisons": comparisons,
    }

