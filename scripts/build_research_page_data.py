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

