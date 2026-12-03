"""Frozen deterministic baseline labels over candidate evidence excerpts."""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import Any


TOPIC_FIELDS = (
    "market_stance",
    "inflation_focus",
    "rate_direction",
    "risk_appetite",
    "horizon",
)


def _matched_rules(
    text: str,
    rules: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    lowered = text.lower()
    matches = []
    for rule in rules:
        occurrences = lowered.count(rule["pattern"].lower())
        if occurrences:
            matches.append(
                {
                    "rule_id": rule["id"],
                    "label": rule["label"],
                    "weight": rule["weight"],
                    "occurrences": occurrences,
                    "score": rule["weight"] * occurrences,
                }
            )
    return matches


def _confidence(label: str, top_score: int, second_score: int, evidence_count: int) -> str:
    if label in {"unclear", "not_mentioned"}:
        return "low" if label == "unclear" else "medium"
    if top_score >= 4 and top_score >= second_score * 1.5 and evidence_count >= 2:
        return "high"
    if top_score >= 2 and top_score - second_score >= 2:
        return "medium"
    return "low"


def classify_document(
    document_id: str,
    field: str,
    excerpts: list[dict[str, Any]],
    rules: list[dict[str, Any]],
    config: dict[str, Any],
) -> dict[str, Any]:
    topic_excerpts = [
        excerpt for excerpt in excerpts if field in excerpt["candidate_topics"]
    ]
    label_scores: Counter[str] = Counter()
    label_evidence: dict[str, list[dict[str, Any]]] = defaultdict(list)
    label_rules: dict[str, list[str]] = defaultdict(list)

    for excerpt in topic_excerpts:
        matches = _matched_rules(excerpt["quote"], rules)
        seen_rules: set[str] = set()
        for match in matches:
            label = match["label"]
            label_scores[label] += match["score"]
            if match["rule_id"] not in seen_rules:
                label_rules[label].append(match["rule_id"])
                seen_rules.add(match["rule_id"])
            if excerpt["excerpt_id"] not in {
                evidence["excerpt_id"] for evidence in label_evidence[label]
            }:
                label_evidence[label].append(
                    {
                        "excerpt_id": excerpt["excerpt_id"],
                        "locator": excerpt["locator"],
                        "quote_sha256": excerpt["quote_sha256"],
                        "score": match["score"],
                    }
                )

    ranked = label_scores.most_common()
    top_label = None
    top_score = 0
    second_score = 0
    evidence_label = None
    rationale_code = ""
    if len(ranked) >= 2:
        first_label, top_score = ranked[0]
        second_label, second_score = ranked[1]
        if (
            second_score >= config["mixed_min_score_each"]
            and top_score - second_score <= config["mixed_max_margin"]
        ):
            top_label = "mixed"
            evidence_label = first_label
            rationale_code = "conflicting_rule_scores_within_tolerance"
            mixed_evidence = (
                label_evidence[first_label] + label_evidence[second_label]
            )[: config["max_evidence_per_field"]]
        else:
            top_label = first_label
            evidence_label = first_label
            rationale_code = "highest_rule_score"
    elif ranked:
        top_label, top_score = ranked[0]
        evidence_label = top_label
        rationale_code = "only_label_with_rule_hits"
    elif topic_excerpts:
        top_label = "unclear"
        rationale_code = "topic_present_without_specific_label_rule_hit"
    else:
        top_label = "not_mentioned"
        rationale_code = "no_candidate_excerpts_for_topic"

    if top_label == "mixed":
        evidence = mixed_evidence
        rule_ids = sorted(
            set(label_rules[ranked[0][0]] + label_rules[ranked[1][0]])
        )
    elif evidence_label and evidence_label in label_evidence:
        evidence = sorted(
            label_evidence[evidence_label],
            key=lambda item: (-item["score"], item["excerpt_id"]),
        )[: config["max_evidence_per_field"]]
        rule_ids = sorted(set(label_rules[evidence_label]))
    else:
        evidence = topic_excerpts[: config["max_evidence_per_field"]]
        evidence = [
            {
                "excerpt_id": item["excerpt_id"],
                "locator": item["locator"],
                "quote_sha256": item["quote_sha256"],
                "score": 0,
            }
            for item in evidence
        ]
        rule_ids = []

    return {
        "document_id": document_id,
        "field": field,
        "label": top_label,
        "confidence": _confidence(top_label, top_score, second_score, len(evidence)),
        "label_source": "deterministic_rule_table_v1",
        "basis": "candidate_excerpts_not_full_document",
        "classification_status": "baseline_only_unreviewed",
        "human_review_status": "not_reviewed",
        "rule_ids": rule_ids,
        "label_scores": dict(sorted(label_scores.items())),
        "topic_excerpt_count": len(topic_excerpts),
        "evidence": evidence,
        "rationale_code": rationale_code,
        "direct_trade_instruction": False,
    }


def build_baseline(
    evidence_catalog: dict[str, Any],
    rule_config: dict[str, Any],
    evidence_catalog_sha256: str,
    rule_config_sha256: str,
) -> dict[str, Any]:
    by_document: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for excerpt in evidence_catalog["excerpts"]:
        by_document[excerpt["document_id"]].append(excerpt)

    records = []
    for document in evidence_catalog["documents"]:
        document_id = document["document_id"]
        for field in TOPIC_FIELDS:
            records.append(
                classify_document(
                    document_id,
                    field,
                    by_document[document_id],
                    rule_config["labels"][field],
                    rule_config,
                )
            )

    distributions = {
        field: dict(
            sorted(
                Counter(
                    record["label"]
                    for record in records
                    if record["field"] == field
                ).items()
            )
        )
        for field in TOPIC_FIELDS
    }
    return {
        "schema_version": "deterministic-rule-baseline-v1",
        "generated_for": "2026-12-03",
        "status": "baseline_complete_unreviewed",
        "rule_config": "configs/rule_table_v1.json",
        "rule_config_sha256": rule_config_sha256,
        "evidence_catalog": "data_sources/evidence_catalog.json",
        "evidence_catalog_sha256": evidence_catalog_sha256,
        "label_source": "deterministic_rule_table_v1",
        "human_reference_available": False,
        "llm_used": False,
        "direct_trade_instruction": False,
        "summary": {
            "documents": len({record["document_id"] for record in records}),
            "records": len(records),
            "label_distributions": distributions,
            "unclear_count": sum(record["label"] == "unclear" for record in records),
            "not_mentioned_count": sum(
                record["label"] == "not_mentioned" for record in records
            ),
        },
        "records": records,
    }

