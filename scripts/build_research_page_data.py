"""Generate the browser data bundle for the static research page."""

from __future__ import annotations

import json
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def load(relative: str) -> dict:
    return json.loads((PROJECT_ROOT / relative).read_text(encoding="utf-8"))


def main() -> None:
    manifest = load("data_sources/manifest.json")
    extraction = load("data_sources/text_extraction_manifest.json")
    evidence = load("data_sources/evidence_catalog.json")
    evaluation = load("data_sources/baseline_evaluation_full_v1.json")
    monthly = load("data_sources/monthly_signal_table_v1.json")
    requests = load("data_sources/overlay_requests_v1.json")
    backtest = load("data_sources/backtest_integration_v1.json")
    provisional_reference = load("annotations/provisional_reference_v1.json")
    extraction_by_id = {
        item["document_id"]: item for item in extraction["documents"]
    }
    documents = []
    for item in manifest["documents"]:
        extracted = extraction_by_id[item["document_id"]]
        documents.append(
            {
                "document_id": item["document_id"],
                "publisher": item["publisher"],
                "document_family": item["document_family"],
                "title": item["title"],
                "publication_date": item["publication_date"],
                "publication_year": item["publication_date"][:4],
                "publication_timezone": item["publication_timezone"],
                "available_at_utc": item["available_at_utc"],
                "status": item["status"],
                "format": item["format"],
                "mime_type": item["mime_type"],
                "http_status": item["http_status"],
                "bytes": item["bytes"],
                "sha256": item["sha256"],
                "direct_url": item["direct_url"],
                "landing_page": item["landing_page"],
                "raw_redistributed": item["raw_redistributed"],
                "rights_status": item["rights_status"],
                "time_precision": item["time_precision"],
                "availability_basis": item["availability_basis"],
                "text_route": item["text_route"],
                "has_text_layer": item["has_text_layer"],
                "page_count": item.get("page_count"),
                "block_count": extracted["block_count"],
                "parser": extracted["parser"],
                "text_chars": extracted["text_chars"],
                "locator_coverage": extracted["locator_coverage"],
                "extraction_status": extracted["status"],
            }
        )
    documents_by_id = {item["document_id"]: item for item in documents}
    field_confidence = {}
    for document in provisional_reference["documents"]:
        for field, record in document["fields"].items():
            field_confidence[(document["document_id"], field)] = record["confidence"]
    confidence_rank = {"low": 1, "medium": 2, "high": 3}
    evidence_rows = []
    confidence_counts = {"high": 0, "medium": 0, "low": 0}
    for excerpt in evidence["excerpts"]:
        document = documents_by_id[excerpt["document_id"]]
        linked_confidence = []
        for field in excerpt["candidate_topics"]:
            confidence = field_confidence.get((excerpt["document_id"], field))
            if confidence:
                linked_confidence.append(
                    {"field": field, "linked_confidence": confidence}
                )
        linked_confidence.sort(
            key=lambda item: (-confidence_rank[item["linked_confidence"]], item["field"])
        )
        top_confidence = (
            linked_confidence[0]["linked_confidence"]
            if linked_confidence
            else "unscored"
        )
        if top_confidence in confidence_counts:
            confidence_counts[top_confidence] += 1
        evidence_rows.append(
            {
                "excerpt_id": excerpt["excerpt_id"],
                "document_id": excerpt["document_id"],
                "publisher": excerpt["publisher"],
                "source_title": excerpt["source_title"],
                "source_url": excerpt["source_url"],
                "publication_date": excerpt["publication_date"],
                "publication_year": excerpt["publication_date"][:4],
                "available_at_utc": excerpt["available_at_utc"],
                "block_id": excerpt["block_id"],
                "locator": excerpt["locator"],
                "section_path": excerpt["section_path"],
                "page": excerpt["page"],
                "block_char_start": excerpt["block_char_start"],
                "block_char_end": excerpt["block_char_end"],
                "quote": excerpt["quote"],
                "quote_chars": excerpt["quote_chars"],
                "quote_sha256": excerpt["quote_sha256"],
                "candidate_topics": excerpt["candidate_topics"],
                "topic_keyword_counts": excerpt["topic_keyword_counts"],
                "selection_method": excerpt["selection_method"],
                "label": excerpt["label"],
                "classification_status": excerpt["classification_status"],
                "human_review_status": excerpt["human_review_status"],
                "direct_trade_instruction": excerpt["direct_trade_instruction"],
                "format": document["format"],
                "text_route": document["text_route"],
                "parser": document["parser"],
                "extraction_status": document["extraction_status"],
                "document_sha256": document["sha256"],
                "linked_confidence": linked_confidence,
                "top_linked_confidence": top_confidence,
            }
        )
    evidence_rows_by_id = {
        row["excerpt_id"]: row for row in evidence_rows
    }
    evidence_rows_by_locator_quote = {
        (row["locator"], row["quote"]): row for row in evidence_rows
    }
    comparison_rows = []
    for comparison in evaluation["comparisons"]:
        baseline_evidence = []
        for item in comparison["baseline_evidence"]:
            excerpt = evidence_rows_by_id.get(item["excerpt_id"], {})
            baseline_evidence.append(
                {
                    **item,
                    "quote": excerpt.get("quote"),
                    "block_id": excerpt.get("block_id"),
                    "document_id": comparison["document_id"],
                }
            )
        reference_evidence = []
        for item in comparison["reference_evidence"]:
            excerpt = evidence_rows_by_locator_quote.get(
                (item["locator"], item.get("quote"))
            )
            reference_evidence.append(
                {
                    **item,
                    "excerpt_id": excerpt["excerpt_id"] if excerpt else None,
                    "block_id": excerpt["block_id"] if excerpt else None,
                    "document_id": comparison["document_id"],
                }
            )
        comparison_rows.append(
            {
                "comparison_id": (
                    f"{comparison['document_id']}|{comparison['field']}"
                ),
                "document_id": comparison["document_id"],
                "field": comparison["field"],
                "baseline_label": comparison["baseline_label"],
                "reference_label": comparison["reference_label"],
                "baseline_confidence": comparison["baseline_confidence"],
                "reference_confidence": comparison["reference_confidence"],
                "label_matches": comparison["label_matches"],
                "error_category": comparison["error_category"],
                "baseline_rationale_code": comparison["baseline_rationale_code"],
                "reference_rationale": comparison["reference_rationale"],
                "baseline_evidence": baseline_evidence,
                "reference_evidence": reference_evidence,
            }
        )
    field_order = [
        "market_stance",
        "inflation_focus",
        "rate_direction",
        "risk_appetite",
        "horizon",
    ]
    comparison_by_key = {
        (row["document_id"], row["field"]): row for row in comparison_rows
    }
    matrix_rows = []
    for document in documents:
        cells = [
            comparison_by_key[(document["document_id"], field)]
            for field in field_order
        ]
        matrix_rows.append(
            {
                "document_id": document["document_id"],
                "publisher": document["publisher"],
                "title": document["title"],
                "publication_date": document["publication_date"],
                "format": document["format"],
                "text_route": document["text_route"],
                "agreement_count": sum(cell["label_matches"] for cell in cells),
                "comparison_count": len(cells),
                "cells": cells,
            }
        )
    agreement_count = sum(row["label_matches"] for row in comparison_rows)
    reconciliation = {
        "documents": len(matrix_rows),
        "fields": len(field_order),
        "comparisons": len(comparison_rows),
        "agreements": agreement_count,
        "expectedAgreements": evaluation["summary"]["agreements"],
        "delta": agreement_count - evaluation["summary"]["agreements"],
    }

    payload = {
        "meta": {
            "title": "Document Signal Lab",
            "asOf": "2026-12-16",
            "classification": "Public-data paper research. Not live PnL or investment advice.",
            "repository": "https://github.com/Aayloo/document-signal-lab",
        },
        "sources": {
            "documents": manifest["frozen_count"],
            "publishers": sorted({item["publisher"] for item in manifest["documents"]}),
            "pdf": sum(item["format"] == "pdf" for item in manifest["documents"]),
            "html": sum(item["format"] == "html" for item in manifest["documents"]),
            "rows": documents,
        },
        "extraction": extraction["summary"],
        "evidence": {
            "schemaVersion": evidence["schema_version"],
            "generatedFor": evidence["generated_for"],
            "status": evidence["status"],
            "sourceManifestSha256": evidence["source_manifest_sha256"],
            "extractionManifestSha256": evidence["extraction_manifest_sha256"],
            "summary": evidence["summary"],
            "selection": evidence["selection"],
            "confidenceBasis": (
                "Top provisional field confidence among candidate topics; "
                "not excerpt classification accuracy or independent human gold."
            ),
            "confidenceCounts": confidence_counts,
            "referenceProvenance": {
                "schemaVersion": provisional_reference["schema_version"],
                "status": provisional_reference["status"],
                "reviewMode": provisional_reference["review_mode"],
                "reviewerId": provisional_reference["reviewer_id"],
                "humanReviewed": provisional_reference["human_reviewed"],
                "independentOfBaseline": provisional_reference[
                    "independent_of_baseline"
                ],
                "intendedUse": provisional_reference["intended_use"],
            },
            "rows": evidence_rows,
        },
        "quality": {
            "summary": evaluation["summary"],
            "fields": evaluation["fields"],
            "confidence": evaluation["confidence_strata"]["reference"],
            "metricInterpretation": evaluation["metric_interpretation"],
            "referenceProvenance": evaluation["reference_provenance"],
            "comparisons": comparison_rows,
            "matrix": {
                "fields": field_order,
                "rows": matrix_rows,
                "reconciliation": reconciliation,
            },
        },
        "signals": {
            "summary": monthly["summary"],
            "rows": [
                {
                    "decision_date": row["decision_date"],
                    "document_count": row["document_count"],
                    "overlay_eligible": row["overlay_eligible"],
                    "fields": row["fields"],
                }
                for row in monthly["rows"]
            ],
        },
        "overlay": {
            "summary": requests["summary"],
            "mappingVersion": requests["mapping_version"],
            "mappingStatus": requests["mapping_status"],
            "requests": [
                {
                    "decision_date": item["decision_date"],
                    "request_status": item["request_status"],
                    "gross_overlay": item["gross_overlay"],
                    "target_gross_bps": item["target_gross_bps"],
                    "field_contributions": item["field_contributions"],
                    "asset_deltas": item["asset_deltas"],
                    "source_document_ids": item["source_document_ids"],
                }
                for item in requests["requests"]
            ],
        },
        "backtest": {
            "evaluation": backtest["evaluation"],
            "engine": {
                "resultContract": backtest["engine"]["result_contract"],
                "costBps": backtest["engine"]["cost_bps"],
                "l1SaaReproduced": backtest["engine"]["l1_saa_reproduced"],
            },
            "summary": backtest["summary"],
            "metrics": backtest["metrics"],
            "increments": backtest["increments_overlay_minus_baseline"],
            "attribution": backtest["attribution_summary"],
            "contributionGroups": backtest["contribution_groups"],
            "monthly": backtest["monthly"],
            "limitations": backtest["limitations"],
        },
    }
    target = PROJECT_ROOT / "site" / "data.js"
    target.write_text(
        "window.DSL_DATA = " + json.dumps(payload, indent=2, ensure_ascii=False) + ";\n",
        encoding="utf-8",
    )
    print(f"Wrote {target}")


if __name__ == "__main__":
    main()

