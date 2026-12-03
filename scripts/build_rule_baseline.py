"""Build the frozen deterministic baseline labels from candidate excerpts."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from document_signal_lab.rules import build_baseline


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--evidence-catalog", default="data_sources/evidence_catalog.json")
    parser.add_argument("--rule-config", default="configs/rule_table_v1.json")
    parser.add_argument(
        "--output",
        default="data_sources/deterministic_baseline_v1.json",
    )
    args = parser.parse_args()

    catalog_path = (PROJECT_ROOT / args.evidence_catalog).resolve()
    rules_path = (PROJECT_ROOT / args.rule_config).resolve()
    output_path = (PROJECT_ROOT / args.output).resolve()

    evidence_catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
    rule_config = json.loads(rules_path.read_text(encoding="utf-8"))
    baseline = build_baseline(
        evidence_catalog,
        rule_config,
        sha256_file(catalog_path),
        sha256_file(rules_path),
    )
    baseline["generated_at_utc"] = datetime.now(timezone.utc).isoformat().replace(
        "+00:00", "Z"
    )
    output_path.write_text(
        json.dumps(baseline, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(baseline["summary"], indent=2, ensure_ascii=False))
    print(f"Baseline: {output_path}")


if __name__ == "__main__":
    main()

