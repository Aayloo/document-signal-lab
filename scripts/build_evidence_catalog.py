"""Build the unlabelled candidate-evidence catalog from local text blocks."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from document_signal_lab.evidence import build_catalog


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source-manifest", default="data_sources/manifest.json")
    parser.add_argument(
        "--extraction-manifest",
        default="data_sources/text_extraction_manifest.json",
    )
    parser.add_argument("--config", default="configs/evidence_keywords_v1.json")
    parser.add_argument("--output", default="data_sources/evidence_catalog.json")
    args = parser.parse_args()

    source_path = (PROJECT_ROOT / args.source_manifest).resolve()
    extraction_path = (PROJECT_ROOT / args.extraction_manifest).resolve()
    config_path = (PROJECT_ROOT / args.config).resolve()
    output_path = (PROJECT_ROOT / args.output).resolve()

    source_manifest = json.loads(source_path.read_text(encoding="utf-8"))
    extraction_manifest = json.loads(extraction_path.read_text(encoding="utf-8"))
    config = json.loads(config_path.read_text(encoding="utf-8"))
    catalog = build_catalog(
        source_manifest,
        extraction_manifest,
        config,
        sha256_file(source_path),
        sha256_file(extraction_path),
        sha256_file(config_path),
    )
    catalog["generated_at_utc"] = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
    output_path.write_text(
        json.dumps(catalog, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(catalog["summary"], indent=2, ensure_ascii=False))
    print(f"Catalog: {output_path}")


if __name__ == "__main__":
    main()

