"""Run the costed L1 SAA versus document-overlay paper comparison."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from document_signal_lab.l1_adapter import run_l1_backtest


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--l1-integration", default="configs/l1_integration.json")
    parser.add_argument("--overlay-requests", default="data_sources/overlay_requests_v1.json")
    parser.add_argument("--mapping", default="configs/signal_asset_map_v1.json")
    parser.add_argument("--output", default="data_sources/backtest_integration_v1.json")
    args = parser.parse_args()

    integration_path = (PROJECT_ROOT / args.l1_integration).resolve()
    overlay_path = (PROJECT_ROOT / args.overlay_requests).resolve()
    mapping_path = (PROJECT_ROOT / args.mapping).resolve()
    output_path = (PROJECT_ROOT / args.output).resolve()

    integration = json.loads(integration_path.read_text(encoding="utf-8"))
    overlay = json.loads(overlay_path.read_text(encoding="utf-8"))
    mapping = json.loads(mapping_path.read_text(encoding="utf-8"))
    result = run_l1_backtest(integration["l1_project_root"], overlay, mapping)
    result["provenance"] = {
        "integration_config_sha256": sha256_file(integration_path),
        "overlay_requests_sha256": sha256_file(overlay_path),
        "mapping_sha256": sha256_file(mapping_path),
        "l1_public_prices_sha256": sha256_file(
            Path(integration["l1_project_root"]) / "data" / "public_prices.csv"
        ),
        "generated_at_utc": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
    }
    output_path.write_text(
        json.dumps(result, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(result["metrics"], indent=2))
    print(json.dumps(result["increments_overlay_minus_baseline"], indent=2))
    print(f"Backtest: {output_path}")


if __name__ == "__main__":
    main()

