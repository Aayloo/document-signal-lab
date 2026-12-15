"""Day 1 contracts for public documents, evidence and the L1 handoff."""

from __future__ import annotations

import csv
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable
from urllib.parse import urlparse


PROJECT_ROOT = Path(__file__).resolve().parents[2]
ANNOTATION_FIELDS = (
    "market_stance",
    "inflation_focus",
    "rate_direction",
    "risk_appetite",
    "horizon",
)
TEMPLATE_COLUMNS = (
    "document_id",
    "annotator_id",
    "reviewed_at_utc",
    "market_stance",
    "inflation_focus",
    "rate_direction",
    "risk_appetite",
    "horizon",
    "evidence_locators",
    "evidence_quotes",
    "confidence",
    "review_status",
    "notes",
)
DOCUMENT_FAMILIES = {
    "central_bank_policy_statement",
    "central_bank_policy_summary",
    "central_bank_report",
    "central_bank_macro_report",
    "central_bank_financial_stability_report",
    "financial_stability_report",
    "multilateral_macro_report",
    "multilateral_financial_report",
    "fiscal_monitor",
    "regional_macro_forecast",
}


def load_json(path: str | Path) -> dict[str, Any]:
    """Load one JSON object with a useful path-specific error."""
    target = Path(path)
    payload = json.loads(target.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"{target} must contain a JSON object.")
    return payload


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def validate_candidate_manifest(manifest: dict[str, Any]) -> None:
    """Validate the bounded set of frozen public source documents."""
    _require(manifest.get("schema_version") == "document-signal-manifest-v2", "Unexpected manifest schema.")
    _require(manifest.get("status") == "frozen_public_sources", "Source set must be frozen.")
    scope = manifest.get("scope")
    _require(isinstance(scope, dict), "Manifest scope is missing.")
    _require(scope.get("public_access_only") is True, "Only public sources are allowed.")
    _require(scope.get("paid_or_restricted_content") is False, "Restricted sources are prohibited.")
    _require(scope.get("employer_data") is False, "Employer data is prohibited.")
    _require(scope.get("raw_third_party_redistribution") is False, "Raw third-party redistribution is prohibited.")
    _require(scope.get("raw_committed") is False, "Raw source files must remain local.")

    documents = manifest.get("documents")
    _require(isinstance(documents, list), "Manifest documents must be a list.")
    _require(10 <= len(documents) <= 20, "Manifest must contain 10 to 20 frozen documents.")
    _require(manifest.get("candidate_count") == len(documents), "candidate_count does not match documents.")
    _require(manifest.get("frozen_count") == len(documents), "frozen_count does not match documents.")

    ids: list[str] = []
    direct_urls: list[str] = []
    for document in documents:
        _require(isinstance(document, dict), "Every document entry must be an object.")
        document_id = document.get("document_id")
        _require(isinstance(document_id, str) and document_id, "Document ID is missing.")
        ids.append(document_id)
        _require(document.get("status") == "frozen", f"{document_id} must be frozen.")
        _require(document.get("http_status") == 200, f"{document_id} must have HTTP status 200.")
        _require(document.get("document_family") in DOCUMENT_FAMILIES, f"{document_id} has an unknown family.")
        _require(document.get("required_fields") == list(ANNOTATION_FIELDS), f"{document_id} field list is inconsistent.")
        _require(
            document.get("field_extraction_status") == "not_started_day2_scope",
            f"{document_id} must not have field extraction on Day 2.",
        )
        _require(document.get("raw_redistributed") is False, f"{document_id} cannot redistribute raw content.")
        landing_page = document.get("landing_page")
        _require(isinstance(landing_page, str), f"{document_id} landing page is missing.")
        parsed = urlparse(landing_page)
        _require(parsed.scheme == "https" and bool(parsed.netloc), f"{document_id} must use an HTTPS landing page.")
        direct_url = document.get("direct_url")
        _require(isinstance(direct_url, str), f"{document_id} direct URL is missing.")
        parsed_direct = urlparse(direct_url)
        _require(
            parsed_direct.scheme == "https" and bool(parsed_direct.netloc),
            f"{document_id} must use an HTTPS direct URL.",
        )
        direct_urls.append(direct_url)
        _require(
            isinstance(document.get("publication_time_basis"), str)
            or (
                isinstance(document.get("publication_date"), str)
                and isinstance(document.get("publication_timezone"), str)
            ),
            f"{document_id} must document release-time and timezone handling.",
        )
        _require(document.get("time_precision") == "date_only_conservative", f"{document_id} time precision is invalid.")
        available_at = datetime.fromisoformat(document["available_at_utc"].replace("Z", "+00:00"))
        published_at = datetime.fromisoformat(document["publication_date"]).replace(tzinfo=timezone.utc)
        _require(available_at >= published_at, f"{document_id} becomes available before its publication date.")
        _require(len(document.get("sha256", "")) == 64, f"{document_id} SHA-256 is invalid.")
        _require(int(document.get("bytes", 0)) > 0, f"{document_id} byte size is invalid.")
        document_format = document.get("format")
        _require(document_format in {"html", "pdf"}, f"{document_id} format is invalid.")
        if document_format == "pdf":
            _require(document.get("text_route") == "pdf_text_layer", f"{document_id} must use the PDF parser route.")
            _require(isinstance(document.get("has_text_layer"), bool), f"{document_id} text-layer status is missing.")
        else:
            _require(document.get("text_route") == "html", f"{document_id} must use the HTML route.")
            _require(document.get("has_text_layer") is None, f"{document_id} HTML text-layer status must be null.")

    _require(len(ids) == len(set(ids)), "Document IDs must be unique.")
    _require(len(direct_urls) == len(set(direct_urls)), "Direct source URLs must be unique.")
    source_config = PROJECT_ROOT / manifest.get("source_config", "")
    _require(source_config.is_file(), "Source configuration is missing.")
    source_config_hash = hashlib.sha256(source_config.read_bytes()).hexdigest()
    _require(source_config_hash == manifest.get("source_config_sha256"), "Source-config hash does not reconcile.")


def validate_project_config(config: dict[str, Any]) -> None:
    """Validate project-level overlay and disclosure guardrails."""
    _require(config.get("research_classification") == "paper_research_public_data_only", "Unexpected research class.")
    _require(config.get("base_currency") == "HKD", "The reused L1 workflow is HKD based.")
    _require(config.get("decision_frequency") == "monthly", "The demo is deliberately monthly.")
    _require(config.get("employer_data_allowed") is False, "Employer data must remain prohibited.")
    _require(config.get("raw_third_party_redistribution") is False, "Raw redistribution must remain prohibited.")
    _require(config.get("fields") == list(ANNOTATION_FIELDS), "Project fields differ from the annotation contract.")
    low = float(config.get("overlay_total_abs_min", -1))
    high = float(config.get("overlay_total_abs_max", -1))
    _require(0.03 <= low <= high <= 0.05, "Gross overlay must stay within the requested 3%-5% band.")
    _require(config.get("missing_signal_default") == "no_change", "Missing evidence must default to no change.")
    _require(int(config.get("minimum_documents_for_overlay", 0)) >= 2, "At least two documents are required.")


def validate_integration_config(config: dict[str, Any]) -> None:
    """Validate the contract that hands signals to the existing L1 engine."""
    root = Path(config.get("l1_project_root", ""))
    _require(root.is_dir(), "Configured L1 project root does not exist.")
    _require((root / config.get("l1_policy_file", "")).is_file(), "L1 policy file is missing.")
    _require((root / config.get("l1_results_file", "")).is_file(), "L1 results file is missing.")
    _require((root / config.get("l1_performance_file", "")).is_file(), "L1 performance history is missing.")
    _require(config.get("l1_result_contract") == "cairn-results-v4", "Unexpected L1 result contract.")
    _require(config.get("baseline_strategy") == "L1 SAA", "The primary comparator must be L1 SAA.")
    _require(config.get("decision_cutoff_hkt") == "17:00", "The point-in-time cutoff must stay explicit.")
    _require(config.get("signal_available_by_utc") is True, "Signals must use UTC availability.")
    _require(config.get("require_costed_comparison") is True, "Costs cannot be omitted.")
    _require(config.get("require_attribution_reconciliation") is True, "Attribution must reconcile.")
    max_bps = float(config.get("transaction_cost_bps", -1))
    _require(max_bps >= 0, "Transaction costs must be non-negative.")

    low = float(config.get("overlay_total_abs_min", -1))
    high = float(config.get("overlay_total_abs_max", -1))
    _require(0.03 <= low <= high <= 0.05, "Integration overlay must stay within 3%-5%.")
    per_asset = float(config.get("per_asset_overlay_abs_max", -1))
    _require(0 < per_asset <= high, "Per-asset overlay cap is invalid.")
    _require(
        config.get("overlay_mapping_status")
        in {"not_frozen", "frozen_before_market_results"},
        "Overlay mapping status is invalid.",
    )
    _require(config.get("mapping_must_be_frozen_before_results") is True, "Mapping pre-registration is missing.")


def validate_annotation_header(header: Iterable[str]) -> None:
    """Validate the human-label CSV header without requiring filled labels."""
    actual = tuple(header)
    _require(actual == TEMPLATE_COLUMNS, f"Annotation columns must be {TEMPLATE_COLUMNS}, got {actual}.")


def load_annotation_template(path: str | Path) -> list[dict[str, str]]:
    """Load the human-label template and validate its stable columns."""
    with Path(path).open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        validate_annotation_header(reader.fieldnames or ())
        return list(reader)

