"""Compare the deterministic baseline with the provisional annotation batch."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from document_signal_lab.evaluation import evaluate


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--baseline", default="data_sources/deterministic_baseline_v1.json")
    parser.add_argument(
        "--reference-batch",
        default="annotations/provisional_reference_v1.json",
    )
    parser.add_argument(
        "--output",
        default="data_sources/baseline_evaluation_full_v1.json",
    )
    args = parser.parse_args()

    baseline_path = (PROJECT_ROOT / args.baseline).resolve()
    reference_path = (PROJECT_ROOT / args.reference_batch).resolve()
    output_path = (PROJECT_ROOT / args.output).resolve()

    baseline = json.loads(baseline_path.read_text(encoding="utf-8"))
    reference = json.loads(reference_path.read_text(encoding="utf-8"))
    evaluation = evaluate(
        baseline,
        reference,
        sha256_file(baseline_path),
        sha256_file(reference_path),
    )
    generated_at = datetime.now(timezone.utc)
    evaluation["generated_for"] = generated_at.date().isoformat()
    evaluation["generated_at_utc"] = generated_at.isoformat().replace("+00:00", "Z")
    output_path.write_text(
        json.dumps(evaluation, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(evaluation["summary"], indent=2, ensure_ascii=False))
    print(f"Evaluation: {output_path}")


if __name__ == "__main__":
    main()

