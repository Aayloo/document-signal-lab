"""Generate bounded overlay requests from eligible monthly signals."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from document_signal_lab.overlay import build_overlay_requests


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--monthly-signals", default="data_sources/monthly_signal_table_v1.json")
    parser.add_argument("--mapping", default="configs/signal_asset_map_v1.json")
    parser.add_argument("--l1-integration", default="configs/l1_integration.json")
    parser.add_argument("--output", default="data_sources/overlay_requests_v1.json")
    args = parser.parse_args()

    monthly_path = (PROJECT_ROOT / args.monthly_signals).resolve()
    mapping_path = (PROJECT_ROOT / args.mapping).resolve()
    integration_path = (PROJECT_ROOT / args.l1_integration).resolve()
    output_path = (PROJECT_ROOT / args.output).resolve()

    monthly = json.loads(monthly_path.read_text(encoding="utf-8"))
    mapping = json.loads(mapping_path.read_text(encoding="utf-8"))
    integration = json.loads(integration_path.read_text(encoding="utf-8"))
    l1_root = Path(integration["l1_project_root"])
    policy = json.loads((l1_root / integration["l1_policy_file"]).read_text(encoding="utf-8"))
    table = build_overlay_requests(monthly, mapping, policy["policy_weights"])
    table["monthly_signal_sha256"] = sha256_file(monthly_path)
    table["mapping_sha256"] = sha256_file(mapping_path)
    table["l1_policy_path"] = str(
        (l1_root / integration["l1_policy_file"]).relative_to(l1_root)
    ).replace("\\", "/")
    table["l1_policy_sha256"] = sha256_file(l1_root / integration["l1_policy_file"])
    table["generated_at_utc"] = datetime.now(timezone.utc).isoformat().replace(
        "+00:00", "Z"
    )
    output_path.write_text(
        json.dumps(table, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(table["summary"], indent=2))
    print(f"Overlay requests: {output_path}")


if __name__ == "__main__":
    main()

