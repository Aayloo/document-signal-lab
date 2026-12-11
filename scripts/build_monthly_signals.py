"""Build the monthly point-in-time signal table."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from document_signal_lab.signals import build_monthly_signals


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--reference", default="annotations/provisional_reference_v1.json")
    parser.add_argument("--config", default="configs/monthly_signal_v1.json")
    parser.add_argument("--output", default="data_sources/monthly_signal_table_v1.json")
    args = parser.parse_args()

    reference_path = (PROJECT_ROOT / args.reference).resolve()
    config_path = (PROJECT_ROOT / args.config).resolve()
    output_path = (PROJECT_ROOT / args.output).resolve()
    reference = json.loads(reference_path.read_text(encoding="utf-8"))
    config = json.loads(config_path.read_text(encoding="utf-8"))
    table = build_monthly_signals(reference, config)
    table["reference_sha256"] = sha256_file(reference_path)
    table["config_sha256"] = sha256_file(config_path)
    table["generated_at_utc"] = datetime.now(timezone.utc).isoformat().replace(
        "+00:00", "Z"
    )
    output_path.write_text(
        json.dumps(table, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(table["summary"], indent=2))
    print(f"Monthly signals: {output_path}")


if __name__ == "__main__":
    main()

