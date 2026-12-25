from __future__ import annotations

import copy
import json

from bs4 import BeautifulSoup
from jsonschema import Draft202012Validator

from document_signal_lab.contracts import PROJECT_ROOT


def _load(relative: str) -> dict:
    return json.loads((PROJECT_ROOT / relative).read_text(encoding="utf-8"))


def _page_data() -> dict:
    text = (PROJECT_ROOT / "site" / "data.js").read_text(encoding="utf-8")
    prefix = "window.DSL_DATA = "
    assert text.startswith(prefix)
    return json.loads(text[len(prefix) :].strip().removesuffix(";"))


def _valid_human_export() -> dict:
    bundle = _page_data()
    document = next(
        item
        for item in bundle["sources"]["rows"]
        if item["document_id"] == "FED_FOMC_20250129"
    )
    excerpt = next(
        item
        for item in bundle["evidence"]["rows"]
        if item["document_id"] == document["document_id"]
        and "market_stance" in item["candidate_topics"]
    )
    return {
        "schema_version": "manual-review-export-v1",
        "export_kind": "document_signal_lab_manual_review",
        "exported_at_utc": "2026-12-25T10:00:00Z",
        "frozen_research_version": "v1.0",
        "reviewer_id": "qa-reviewer-01",
        "document_id": document["document_id"],
        "field": "market_stance",
        "decision": {
            "label": "risk_on",
            "confidence": "medium",
            "is_abstention": False,
            "abstention_reason": None,
            "rationale": "Economic activity expanded and labour conditions remained solid.",
            "evidence": [
                {
                    "excerpt_id": excerpt["excerpt_id"],
                    "document_id": excerpt["document_id"],
                    "locator": excerpt["locator"],
                    "quote": excerpt["quote"],
                    "quote_sha256": excerpt["quote_sha256"],
                }
            ],
        },
        "review_status": "human_reviewed",
        "human_reviewed": True,
        "independent_review_confirmed": True,
        "reviewed_at_utc": "2026-12-25T10:00:00Z",
        "notes": "QA schema example; not a claim of real human annotation.",
        "direct_trade_instruction": False,
        "provenance": {
            "source_title": document["title"],
            "source_url": document["direct_url"],
            "publication_date": document["publication_date"],
            "available_at_utc": document["available_at_utc"],
            "source_document_sha256": document["sha256"],
            "evidence_catalog_version": bundle["evidence"]["schemaVersion"],
            "source_manifest_sha256": bundle["evidence"]["sourceManifestSha256"],
        },
    }


def _errors(instance: dict) -> list:
    schema = _load("schemas/manual_review_export.schema.json")
    Draft202012Validator.check_schema(schema)
    return list(Draft202012Validator(schema).iter_errors(instance))


def test_manual_review_export_schema_enforces_controlled_labels_evidence_and_human_gate():
    valid = _valid_human_export()
    assert _errors(valid) == []

    unconfirmed = copy.deepcopy(valid)
    unconfirmed["independent_review_confirmed"] = False
    assert _errors(unconfirmed)

    wrong_status = copy.deepcopy(valid)
    wrong_status["review_status"] = "draft"
    assert _errors(wrong_status)

    wrong_field_label = copy.deepcopy(valid)
    wrong_field_label["decision"]["label"] = "above_target"
    assert _errors(wrong_field_label)

    missing_evidence = copy.deepcopy(valid)
    missing_evidence["decision"]["evidence"] = []
    assert _errors(missing_evidence)

    missing_abstention_reason = copy.deepcopy(valid)
    missing_abstention_reason["field"] = "risk_appetite"
    missing_abstention_reason["decision"].update(
        {
            "label": "not_mentioned",
            "is_abstention": True,
            "abstention_reason": None,
            "evidence": [],
        }
    )
    assert _errors(missing_abstention_reason)

    trade_instruction = copy.deepcopy(valid)
    trade_instruction["direct_trade_instruction"] = True
    assert _errors(trade_instruction)

    extra_field = copy.deepcopy(valid)
    extra_field["internal_policy"] = "not allowed"
    assert _errors(extra_field)


def test_manual_review_schema_accepts_valid_draft_and_zero_evidence_abstention():
    draft = _valid_human_export()
    draft["review_status"] = "draft"
    draft["human_reviewed"] = False
    draft["reviewed_at_utc"] = None
    draft["independent_review_confirmed"] = False
    assert _errors(draft) == []

    abstention = copy.deepcopy(draft)
    abstention["field"] = "risk_appetite"
    abstention["decision"] = {
        "label": "not_mentioned",
        "confidence": "medium",
        "is_abstention": True,
        "abstention_reason": "No portfolio risk-appetite preference is stated.",
        "rationale": "The report discusses risks but gives no portfolio risk-appetite instruction.",
        "evidence": [],
    }
    assert _errors(abstention) == []


def test_browser_bundle_exposes_frozen_evidence_provenance_for_review_exports():
    bundle = _page_data()
    catalog = _load("data_sources/evidence_catalog.json")
    evidence_meta = bundle["evidence"]
    assert evidence_meta["schemaVersion"] == catalog["schema_version"]
    assert evidence_meta["generatedFor"] == catalog["generated_for"]
    assert evidence_meta["status"] == catalog["status"]
    assert evidence_meta["sourceManifestSha256"] == catalog["source_manifest_sha256"]
    assert (
        evidence_meta["extractionManifestSha256"]
        == catalog["extraction_manifest_sha256"]
    )
    assert len(evidence_meta["rows"]) == 77


def test_review_draft_workspace_is_unprefilled_controlled_and_explicitly_gated():
    html = (PROJECT_ROOT / "site" / "index.html").read_text(encoding="utf-8")
    soup = BeautifulSoup(html, "html.parser")
    view = soup.select_one("#view-evidence")
    assert view is not None
    assert [
        (tab["data-evidence-mode"], tab["href"])
        for tab in view.select(".mode-tab[data-evidence-mode]")
    ] == [
        ("excerpts", "#/evidence"),
        ("matrix", "#/evidence?mode=matrix"),
        ("review", "#/evidence?mode=review"),
    ]
    pane = view.select_one("#review-draft-pane[hidden]")
    assert pane is not None
    assert "不会从 provisional reference 预填答案" in str(pane)
    assert "Auto-added human gold" in str(pane)
    assert pane.select_one("#reviewReviewer[type='text']") is not None
    assert pane.select_one("select#reviewDocument") is not None
    assert pane.select_one("select#reviewField") is not None
    assert pane.select_one("select#reviewLabel") is not None
    assert pane.select_one("select#reviewConfidence") is not None
    assert pane.select_one("#reviewAbstention[type='checkbox']") is not None
    assert pane.select_one("#reviewAbstentionReason") is not None
    assert pane.select_one("#reviewEvidenceList") is not None
    independent = pane.select_one("#reviewIndependentFlag[type='checkbox']")
    assert independent is not None
    assert not independent.has_attr("checked")
    assert pane.select_one("#reviewValidateButton[type='button']") is not None
    assert pane.select_one("#reviewMarkButton[type='button']") is not None
    assert pane.select_one("#reviewExportButton[type='button']") is not None
    assert pane.select_one("#reviewValidationSummary[hidden]") is not None
    assert soup.select_one("#reviewInspector[hidden]") is not None
    assert "localStorage" in str(pane)
    assert "Mark human reviewed" in str(pane)
    assert "任何后续编辑都会撤销该状态" in str(pane)


def test_review_draft_javascript_contract_persists_validates_and_exports_truthfully():
    html = (PROJECT_ROOT / "site" / "index.html").read_text(encoding="utf-8")
    for contract in (
        "documentSignalLab.manualReview.v1",
        "reviewLabelOptions",
        "reviewAbstentionLabels",
        "validateReviewDraft",
        "validateReviewExportObject",
        "buildReviewExport",
        "handleValidateReview",
        "handleMarkHumanReviewed",
        "handleExportReview",
        "requireIndependent: true",
        "independent_review_confirmed",
        "human_reviewed: false",
        "review_status",
        "manual-review-export-v1",
        "At most 3 excerpts",
        "localStorage.setItem",
        "new Blob",
        "URL.createObjectURL",
    ):
        assert contract in html


def test_day5_browser_qa_covers_local_persistence_schema_exports_and_six_viewports():
    report = _load("reports/v11_day05_manual_review_qa.json")
    assert report["status"] == "pass"
    assert report["manualReviewExportsValidated"] is True
    assert set(report["validatedExportVariants"]) == {
        "human_reviewed",
        "draft_after_edit",
        "abstention_draft",
    }
    assert {item["viewport"] for item in report["reports"]} == {
        "desktop",
        "laptop",
        "tablet",
        "mobile-large",
        "mobile-small",
        "mobile-landscape",
    }
    for item in report["reports"]:
        assert item["scrollWidth"] == item["clientWidth"]
        assert item["reviewPaneVisible"] is True
        assert item["reviewInspectorVisible"] is True
        assert item["reviewEvidenceOptions"] == 5
        assert item["reviewSelectedEvidence"] == 1
        assert item["reviewGridColumns"] == (1 if item["width"] <= 680 else 2)
        assert item["reviewMinTouchHeight"] >= 44
        assert item["reviewHumanCount"] == 1
        assert item["documentScreenshot"] == [item["width"], item["height"]]
        assert item["evidenceScreenshot"] == [item["width"], item["height"]]
        assert item["matrixScreenshot"] == [item["width"], item["height"]]
        assert item["screenshot"] == [item["width"], item["height"]]
        assert item["documentScreenshotNonBlank"] is True
        assert item["evidenceScreenshotNonBlank"] is True
        assert item["matrixScreenshotNonBlank"] is True
        assert item["nonBlank"] is True


def test_day5_github_reference_and_project_state_record_review_boundary():
    review = (PROJECT_ROOT / "reports" / "v11_day05_github_reference.md").read_text(
        encoding="utf-8"
    )
    for repository in (
        "dagster-io/dagster",
        "HumanSignal/label-studio",
        "doccano/doccano",
        "argilla-io/argilla",
    ):
        assert repository in review
    assert "## Adopted patterns" in review
    assert "## Rejected patterns" in review
    assert "No LLM call" in review
    assert "Paid services/APIs used: **none**" in review
    assert "Third-party code/assets copied: **none**" in review
    plan = (PROJECT_ROOT / "docs" / "PRODUCT_V2_15D_PLAN.md").read_text(
        encoding="utf-8"
    )
    log = (PROJECT_ROOT / "logs" / "PROJECT_LOG.md").read_text(encoding="utf-8")
    assert "**Progress:** 5 / 15" in plan
    assert "## v1.1 Day 5 — 2026-12-25" in log
    assert "v1.1 progress: **5 / 15**" in log
