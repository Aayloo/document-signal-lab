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
        },
        "extraction": extraction["summary"],
        "evidence": evidence["summary"],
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

