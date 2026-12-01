"""Extract structured text blocks from the frozen public-document set."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from document_signal_lab.extract import extract_document


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest", default="data_sources/manifest.json")
    parser.add_argument("--extractor-config", default="configs/extractors_v1.json")
    parser.add_argument("--output-dir", default="data/processed/day3/2026-12-01")
    parser.add_argument("--audit-manifest", default="data_sources/text_extraction_manifest.json")
    args = parser.parse_args()

    manifest_path = (PROJECT_ROOT / args.manifest).resolve()
    config_path = (PROJECT_ROOT / args.extractor_config).resolve()
    output_dir = (PROJECT_ROOT / args.output_dir).resolve()
    audit_path = (PROJECT_ROOT / args.audit_manifest).resolve()

    source_manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    config = json.loads(config_path.read_text(encoding="utf-8"))

    documents = []
    for source in source_manifest["documents"]:
        raw_path = PROJECT_ROOT / source["local_file"]
        if not raw_path.is_file():
            raise FileNotFoundError(f"Frozen source is missing: {raw_path}")
        result = extract_document(source, raw_path, output_dir, config)
        documents.append(result)
        print(
            f"{result['document_id']}: {result['status']} "
            f"chars={result['text_chars']} blocks={result['block_count']} "
            f"headings={result['heading_count']} locators={result['locator_coverage']:.2f}"
        )

    summary = {
        "documents": len(documents),
        "pass": sum(item["status"] == "pass" for item in documents),
        "review": sum(item["status"] == "review" for item in documents),
        "html": sum(item["format"] == "html" for item in documents),
        "pdf": sum(item["format"] == "pdf" for item in documents),
        "total_text_chars": sum(item["text_chars"] for item in documents),
        "total_blocks": sum(item["block_count"] for item in documents),
        "total_headings": sum(item["heading_count"] for item in documents),
        "minimum_locator_coverage": min(item["locator_coverage"] for item in documents),
    }
    audit = {
        "schema_version": "text-extraction-manifest-v1",
        "generated_at_utc": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "source_manifest": manifest_path.resolve().relative_to(PROJECT_ROOT).as_posix(),
        "source_manifest_sha256": sha256_file(manifest_path),
        "extractor_config": config_path.resolve().relative_to(PROJECT_ROOT).as_posix(),
        "extractor_config_sha256": sha256_file(config_path),
        "output_directory": output_dir.resolve().relative_to(PROJECT_ROOT).as_posix(),
        "raw_text_committed": False,
        "field_extraction_status": "not_started_day3_scope",
        "scope": {
            "html": "Readable main-content extraction with section and block locators.",
            "pdf": "Text-layer PDF page extraction with page and block locators.",
            "ocr": "Not run."
        },
        "summary": summary,
        "documents": documents,
    }
    audit_path.write_text(json.dumps(audit, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))
    print(f"Audit manifest: {audit_path}")


if __name__ == "__main__":
    main()

