from __future__ import annotations

import json

from bs4 import BeautifulSoup

from document_signal_lab.contracts import PROJECT_ROOT


def _load(relative: str) -> dict:
    return json.loads((PROJECT_ROOT / relative).read_text(encoding="utf-8"))


def _page_data() -> dict:
    text = (PROJECT_ROOT / "site" / "data.js").read_text(encoding="utf-8")
    prefix = "window.DSL_DATA = "
    assert text.startswith(prefix)
    return json.loads(text[len(prefix) :].strip().removesuffix(";"))


def test_browser_bundle_traces_all_77_excerpts_to_document_block_and_locator():
    catalog = _load("data_sources/evidence_catalog.json")
    manifest = _load("data_sources/manifest.json")
    extraction = _load("data_sources/text_extraction_manifest.json")
    rows = _page_data()["evidence"]["rows"]

    assert len(rows) == len(catalog["excerpts"]) == 77
    assert len({row["excerpt_id"] for row in rows}) == 77
    catalog_by_id = {item["excerpt_id"]: item for item in catalog["excerpts"]}
    manifest_by_id = {item["document_id"]: item for item in manifest["documents"]}
    extraction_by_id = {
        item["document_id"]: item for item in extraction["documents"]
    }
    assert {row["excerpt_id"] for row in rows} == set(catalog_by_id)

    source_fields = (
        "document_id",
        "publisher",
        "source_title",
        "source_url",
        "publication_date",
        "available_at_utc",
        "block_id",
        "locator",
        "section_path",
        "page",
        "block_char_start",
        "block_char_end",
        "quote",
        "quote_chars",
        "quote_sha256",
        "candidate_topics",
        "topic_keyword_counts",
        "selection_method",
        "label",
        "classification_status",
        "human_review_status",
        "direct_trade_instruction",
    )
    for row in rows:
        catalog_item = catalog_by_id[row["excerpt_id"]]
        for field in source_fields:
            assert row[field] == catalog_item[field], (row["excerpt_id"], field)
        assert row["document_id"] in row["block_id"]
        assert row["block_id"].startswith(f"{row['document_id']}_B")
        assert row["locator"]
        assert row["section_path"] or row["page"] is not None
        assert row["block_char_end"] > row["block_char_start"]
        assert len(row["quote_sha256"]) == 64
        document = manifest_by_id[row["document_id"]]
        extracted = extraction_by_id[row["document_id"]]
        assert row["source_url"] == document["direct_url"]
        assert row["document_sha256"] == document["sha256"]
        assert row["format"] == document["format"]
        assert row["text_route"] == document["text_route"]
        assert row["parser"] == extracted["parser"]
        assert row["extraction_status"] == extracted["status"]
        assert row["page"] == catalog_item["page"]
        assert row["quote_chars"] == len(row["quote"])


def test_linked_confidence_is_derived_from_provisional_field_reference():
    reference = _load("annotations/provisional_reference_v1.json")
    bundle = _page_data()["evidence"]
    rows = bundle["rows"]
    field_confidence = {
        (document["document_id"], field): record["confidence"]
        for document in reference["documents"]
        for field, record in document["fields"].items()
    }
    rank = {"low": 1, "medium": 2, "high": 3}
    counts = {"high": 0, "medium": 0, "low": 0}

    for row in rows:
        expected = [
            {
                "field": field,
                "linked_confidence": field_confidence[(row["document_id"], field)],
            }
            for field in row["candidate_topics"]
        ]
        expected.sort(
            key=lambda item: (-rank[item["linked_confidence"]], item["field"])
        )
        assert row["linked_confidence"] == expected
        top = max(
            (item["linked_confidence"] for item in expected),
            key=lambda value: rank[value],
        )
        assert row["top_linked_confidence"] == top
        counts[top] += 1

    assert bundle["confidenceCounts"] == counts == {"high": 41, "medium": 33, "low": 3}
    assert "not excerpt classification accuracy" in bundle["confidenceBasis"]
    assert "independent human gold" in bundle["confidenceBasis"]
    provenance = bundle["referenceProvenance"]
    assert provenance["status"] == reference["status"]
    assert provenance["reviewMode"] == reference["review_mode"]
    assert provenance["humanReviewed"] is False
    assert provenance["independentOfBaseline"] is False
    assert provenance["reviewerId"] == "codex-assisted-source-review-v1"


def test_evidence_workspace_is_a_working_read_only_browser_without_chat():
    html = (PROJECT_ROOT / "site" / "index.html").read_text(encoding="utf-8")
    soup = BeautifulSoup(html, "html.parser")
    view = soup.select_one("#view-evidence")
    assert view is not None
    assert view.select_one("#evidenceSearch[type='search']") is not None
    for control in (
        "evidenceDocument",
        "evidenceTopic",
        "evidenceDate",
        "evidenceConfidence",
        "evidenceSort",
    ):
        assert view.select_one(f"select#{control}") is not None
        assert soup.select_one(f"label[for='{control}']") is not None
    assert soup.select_one("label[for='evidenceSearch']") is not None
    assert view.select_one(
        "#evidenceResultStatus[role='status'][aria-live='polite'][aria-atomic='true']"
    )
    assert view.select_one("#evidenceList") is not None
    assert view.select_one("#evidenceEmpty[hidden]") is not None
    assert view.select_one("#evidenceEmptyClear") is not None
    assert "Read-only evidence, not an answer generator" in str(view)
    assert "不代表 excerpt 分类准确率" in str(view)
    assert soup.select_one("#evidenceInspector[hidden]") is not None
    browser_pane = view.select_one("#evidence-browser-pane")
    assert browser_pane is not None
    assert not browser_pane.select("textarea")
    assert "FinRAG" not in str(view)


def test_evidence_interactions_include_url_state_copy_link_and_keyboard():
    html = (PROJECT_ROOT / "site" / "index.html").read_text(encoding="utf-8")
    for contract in (
        "readEvidenceState",
        "writeEvidenceState",
        "copyEvidenceLink",
        "navigator.clipboard?.writeText",
        "document.execCommand(\"copy\")",
        "evidenceCopyStatus",
        "ArrowDown",
        "ArrowUp",
        "data-open-excerpt",
        "Evidence inspector",
        "window.addEventListener(\"popstate\"",
    ):
        assert contract in html


def test_day3_browser_qa_covers_six_viewports_evidence_and_touch_targets():
    report = _load("reports/v11_day03_evidence_browser_qa.json")
    assert report["status"] == "pass"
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
        assert item["evidenceRows"] == 77
        assert item["evidenceMinTouchHeight"] >= 44
        assert item["evidenceInspectorVisible"] is True
        assert item["evidenceInspectorControls"] >= 3
        assert item["evidenceInspectorMinTouchHeight"] >= 44
        assert item["documentRows"] == 16
        assert item["documentScreenshot"] == [item["width"], item["height"]]
        assert item["documentScreenshotNonBlank"] is True
        assert item["screenshot"] == [item["width"], item["height"]]
        assert item["nonBlank"] is True


def test_day3_github_reference_records_anti_rag_boundary_and_zero_cost():
    review = (PROJECT_ROOT / "reports" / "v11_day03_github_reference.md").read_text(
        encoding="utf-8"
    )
    for repository in (
        "dagster-io/dagster",
        "HumanSignal/label-studio",
        "docling-project/docling",
        "AI4Finance-Foundation/FinRAG",
    ):
        assert repository in review
    assert "## Adopted patterns" in review
    assert "## Rejected patterns" in review
    assert "no chat box" in review
    assert "Paid services/APIs used: **none**" in review
    assert "Third-party code/assets copied: **none**" in review
    plan = (PROJECT_ROOT / "docs" / "PRODUCT_V2_15D_PLAN.md").read_text(
        encoding="utf-8"
    )
    log = (PROJECT_ROOT / "logs" / "PROJECT_LOG.md").read_text(encoding="utf-8")
    assert "### Day 3 — Evidence explorer" in plan
    assert "## v1.1 Day 3 — 2026-12-23" in log
    assert "v1.1 progress: **3 / 15**" in log
