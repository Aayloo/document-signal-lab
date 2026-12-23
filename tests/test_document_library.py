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


def test_browser_bundle_exposes_all_manifest_documents_and_block_counts():
    manifest = _load("data_sources/manifest.json")
    extraction = _load("data_sources/text_extraction_manifest.json")
    rows = _page_data()["sources"]["rows"]

    assert len(rows) == manifest["frozen_count"] == 16
    assert len({row["document_id"] for row in rows}) == 16
    assert {row["publisher"] for row in rows} == {
        item["publisher"] for item in manifest["documents"]
    }
    assert sum(row["format"] == "pdf" for row in rows) == 2
    assert sum(row["format"] == "html" for row in rows) == 14

    extraction_by_id = {
        item["document_id"]: item for item in extraction["documents"]
    }
    manifest_by_id = {item["document_id"]: item for item in manifest["documents"]}
    assert {row["document_id"] for row in rows} == set(manifest_by_id)

    metadata_fields = (
        "publisher",
        "document_family",
        "title",
        "publication_date",
        "publication_timezone",
        "available_at_utc",
        "status",
        "format",
        "mime_type",
        "http_status",
        "bytes",
        "sha256",
        "direct_url",
        "landing_page",
        "raw_redistributed",
        "rights_status",
        "time_precision",
        "availability_basis",
        "text_route",
        "has_text_layer",
    )
    for row in rows:
        source = manifest_by_id[row["document_id"]]
        extracted = extraction_by_id[row["document_id"]]
        for field in metadata_fields:
            assert row[field] == source[field], (row["document_id"], field)
        assert row["publication_year"] == source["publication_date"][:4]
        assert row["block_count"] == extracted["block_count"]
        assert row["text_chars"] == extracted["text_chars"]
        assert row["parser"] == extracted["parser"]
        assert row["locator_coverage"] == extracted["locator_coverage"]
        assert row["extraction_status"] == extracted["status"]


def test_documents_workspace_replaces_placeholder_with_working_library_shell():
    html = (PROJECT_ROOT / "site" / "index.html").read_text(encoding="utf-8")
    soup = BeautifulSoup(html, "html.parser")
    view = soup.select_one("#view-documents")
    assert view is not None
    assert "Next build · Day 2" not in str(view)
    assert view.select_one("#docSearch[type='search']") is not None
    for control in (
        "docPublisher",
        "docFormat",
        "docRoute",
        "docYear",
        "docStatus",
        "docSort",
    ):
        assert view.select_one(f"select#{control}") is not None
        assert soup.select_one(f"label[for='{control}']") is not None
    assert soup.select_one("label[for='docSearch']") is not None
    assert soup.select_one("#docSortDirection[type='button']") is not None
    assert view.select_one("#documentResultStatus[role='status'][aria-live='polite'][aria-atomic='true']")
    assert view.select_one("#documentTableBody") is not None
    assert view.select_one("#documentEmpty[hidden]") is not None
    assert view.select_one("#docEmptyClear") is not None
    assert len(view.select(".sort-btn[data-sort]")) == 8
    assert soup.select_one("#sourceInspector[hidden]") is not None
    assert soup.select_one("#contextSections") is not None


def test_document_library_url_state_and_accessible_sort_contract():
    html = (PROJECT_ROOT / "site" / "index.html").read_text(encoding="utf-8")
    for required in (
        "new URLSearchParams",
        "history.replaceState",
        "history.pushState",
        "aria-sort",
        "text_route",
        "available_at_utc",
        "block_count",
        "data-open-document",
        "documentResultStatus",
        "window.addEventListener(\"popstate\"",
    ):
        assert required in html


def test_day2_browser_qa_covers_six_viewports_document_states_and_touch_targets():
    report = _load("reports/v11_day02_document_library_qa.json")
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
        assert item["documentRows"] == 16
        assert item["documentLayout"] == (
            "table-row" if item["width"] > 1180 else "block"
        )
        assert item["responsiveSortControl"] is (item["width"] <= 1180)
        assert item["documentMinTouchHeight"] >= 44
        assert item["sourceMinTouchHeight"] >= 44
        assert item["sourceInspectorVisible"] is True
        assert item["nonBlank"] is True


def test_day2_github_reference_records_adopt_reject_and_zero_cost():
    review = (PROJECT_ROOT / "reports" / "v11_day02_github_reference.md").read_text(
        encoding="utf-8"
    )
    for repository in (
        "sadmann7/tablecn",
        "openstatusHQ/data-table-filters",
        "apache/superset",
        "actualbudget/actual",
        "openbq-org/OpenBB",
    ):
        assert repository in review
    assert "## Adopted patterns" in review
    assert "## Rejected patterns" in review
    assert "Paid services/APIs used: **none**" in review
    assert "Third-party code/assets copied: **none**" in review
    assert "NOASSERTION" in review
    plan = (PROJECT_ROOT / "docs" / "PRODUCT_V2_15D_PLAN.md").read_text(
        encoding="utf-8"
    )
    log = (PROJECT_ROOT / "logs" / "PROJECT_LOG.md").read_text(encoding="utf-8")
    assert "### Day 2 — Document library" in plan
    assert "## v1.1 Day 2 — 2026-12-22" in log
    assert "v1.1 progress: **2 / 15**" in log
