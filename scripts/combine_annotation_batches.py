"""Combine the two provisional review batches into one ordered reference."""

from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--batch-01", default="annotations/batch_01/batch.json")
    parser.add_argument("--batch-02", default="annotations/batch_02/batch.json")
    parser.add_argument("--source-manifest", default="data_sources/manifest.json")
    parser.add_argument("--evidence-catalog", default="data_sources/evidence_catalog.json")
    parser.add_argument("--baseline", default="data_sources/deterministic_baseline_v1.json")
    parser.add_argument("--output", default="annotations/provisional_reference_v1.json")
    args = parser.parse_args()

    paths = {
        "batch_01": (PROJECT_ROOT / args.batch_01).resolve(),
        "batch_02": (PROJECT_ROOT / args.batch_02).resolve(),
        "source_manifest": (PROJECT_ROOT / args.source_manifest).resolve(),
        "evidence_catalog": (PROJECT_ROOT / args.evidence_catalog).resolve(),
        "baseline": (PROJECT_ROOT / args.baseline).resolve(),
        "output": (PROJECT_ROOT / args.output).resolve(),
    }
    batch_01 = json.loads(paths["batch_01"].read_text(encoding="utf-8"))
    batch_02 = json.loads(paths["batch_02"].read_text(encoding="utf-8"))
    source_manifest = json.loads(paths["source_manifest"].read_text(encoding="utf-8"))

    provenance_fields = (
        "review_mode",
        "reviewer_id",
        "human_reviewed",
        "baseline_visible",
        "independent_of_baseline",
        "intended_use",
    )
    for field in provenance_fields:
        if batch_01[field] != batch_02[field]:
            raise ValueError(f"Batch provenance mismatch for {field}.")

    merged = batch_01["documents"] + batch_02["documents"]
    expected = [item["document_id"] for item in source_manifest["documents"]]
    actual = [item["document_id"] for item in merged]
    if actual != expected:
        raise ValueError("Merged document order does not match the frozen source manifest.")
    if len(actual) != 16 or len(set(actual)) != 16:
        raise ValueError("Merged reference must contain 16 unique documents.")

    reference = {
        "schema_version": "provisional-reference-v1",
        "generated_at_utc": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "status": "provisional_reference_complete_pending_independent_human_review",
        "review_mode": batch_01["review_mode"],
        "reviewer_id": batch_01["reviewer_id"],
        "human_reviewed": False,
        "baseline_visible": True,
        "independent_of_baseline": False,
        "intended_use": batch_01["intended_use"],
        "document_count": len(merged),
        "field_record_count": sum(len(item["fields"]) for item in merged),
        "source_batches": [
            {
                "batch_id": batch["batch_id"],
                "path": paths[key].relative_to(PROJECT_ROOT).as_posix(),
                "sha256": sha256_file(paths[key]),
                "document_count": len(batch["documents"]),
            }
            for key, batch in (("batch_01", batch_01), ("batch_02", batch_02))
        ],
        "source_manifest_sha256": sha256_file(paths["source_manifest"]),
        "evidence_catalog_sha256": sha256_file(paths["evidence_catalog"]),
        "baseline_sha256": sha256_file(paths["baseline"]),
        "documents": merged,
    }
    paths["output"].write_text(
        json.dumps(reference, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(
        f"Wrote {reference['document_count']} documents and "
        f"{reference['field_record_count']} field records to {paths['output']}"
    )


if __name__ == "__main__":
    main()

