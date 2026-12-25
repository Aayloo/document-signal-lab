"""Desktop/mobile browser QA for the v1.1 product shell."""

from __future__ import annotations

import json
import subprocess
import sys
import time
import urllib.request
from pathlib import Path
from urllib.parse import urlencode

from PIL import Image
from playwright.sync_api import sync_playwright
from jsonschema import Draft202012Validator


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "tmp" / "qa-v11-day05"
OUTPUT.mkdir(parents=True, exist_ok=True)
PORT = 8771
URL = f"http://127.0.0.1:{PORT}/site/"
ROUTES = (
    "overview",
    "documents",
    "evidence",
    "signals",
    "overlay",
    "backtest",
    "audit",
)


def wait_for(url: str, timeout: float = 10.0) -> None:
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            with urllib.request.urlopen(url, timeout=1) as response:
                if 200 <= response.status < 300:
                    return
        except Exception:
            time.sleep(0.1)
    raise RuntimeError("Timed out waiting for product shell server.")


def current_hash_state(page) -> dict:
    return page.evaluate(
        """() => {
          const query = location.hash.split('?')[1] || '';
          return Object.fromEntries(new URLSearchParams(query));
        }"""
    )


def verify_document_library(page, manifest: dict, extraction: dict) -> None:
    documents = {item["document_id"]: item for item in manifest["documents"]}
    block_counts = {
        item["document_id"]: item["block_count"] for item in extraction["documents"]
    }
    page.goto(f"{URL}#/documents", wait_until="networkidle")
    page.wait_for_function(
        "document.querySelectorAll('#documentTableBody tr').length === 16"
    )

    initial = page.evaluate(
        """() => [...document.querySelectorAll('#documentTableBody tr')].map(row => {
          const cells = [...row.querySelectorAll('td')];
          return {
            id: row.dataset.documentId,
            title: cells[0].querySelector('strong').textContent.trim(),
            publisher: cells[1].querySelector('[title]').getAttribute('title'),
            published: cells[2].querySelector('.cell-mono').textContent.trim(),
            availableDate: cells[3].querySelector('.cell-mono').textContent.trim(),
            availableTime: cells[3].querySelector('.cell-sub').textContent.trim(),
            format: cells[4].textContent.trim(),
            route: cells[5].textContent.replace(/\\s+/g, ' ').trim(),
            blocks: Number(cells[6].textContent.trim()),
            status: cells[7].textContent.trim(),
          };
        })"""
    )
    if len(initial) != 16 or {row["id"] for row in initial} != set(documents):
        raise AssertionError("document library does not render the 16 manifest rows")
    for row in initial:
        source = documents[row["id"]]
        date_part, time_part = source["available_at_utc"].split("T")
        expected_route = (
            "PDF text layer" if source["text_route"] == "pdf_text_layer" else "HTML parse"
        )
        if row["title"] != source["title"]:
            raise AssertionError(f"title mismatch for {row['id']}")
        if row["publisher"] != source["publisher"]:
            raise AssertionError(f"publisher mismatch for {row['id']}")
        if row["published"] != source["publication_date"]:
            raise AssertionError(f"publication date mismatch for {row['id']}")
        if row["availableDate"] != date_part or row["availableTime"] != f"{time_part[:5]} UTC":
            raise AssertionError(f"availability mismatch for {row['id']}: {row}")
        if row["format"] != source["format"].upper():
            raise AssertionError(f"format mismatch for {row['id']}")
        if expected_route not in row["route"] or source["text_route"] not in row["route"]:
            raise AssertionError(f"text route mismatch for {row['id']}: {row['route']}")
        if row["blocks"] != block_counts[row["id"]]:
            raise AssertionError(f"block count mismatch for {row['id']}")
        if source["status"] not in row["status"]:
            raise AssertionError(f"status mismatch for {row['id']}")
    if "16 of 16 documents" not in page.locator("#documentResultStatus").inner_text():
        raise AssertionError("initial result count is incorrect")
    if page.locator("#documentEmpty").is_visible():
        raise AssertionError("empty state is visible with 16 documents")

    page.fill("#docSearch", "fomc")
    page.wait_for_timeout(20)
    if page.locator("#documentTableBody tr").count() != 2:
        raise AssertionError("search did not filter to the two FOMC statements")
    if "2 of 16 documents" not in page.locator("#documentResultStatus").inner_text():
        raise AssertionError("search result count failed")
    if current_hash_state(page).get("q") != "fomc":
        raise AssertionError("search state is missing from URL")
    page.click("#docClearFilters")
    page.wait_for_timeout(20)
    if page.locator("#documentTableBody tr").count() != 16:
        raise AssertionError("clear filters did not restore 16 rows")

    publisher = "Board of Governors of the Federal Reserve System"
    page.select_option("#docPublisher", publisher)
    page.select_option("#docFormat", "pdf")
    page.select_option("#docRoute", "pdf_text_layer")
    page.select_option("#docYear", "2026")
    page.wait_for_timeout(20)
    combined_rows = page.locator("#documentTableBody tr")
    if combined_rows.count() != 1:
        raise AssertionError("combined publisher/format/route/year filter failed")
    if combined_rows.first.get_attribute("data-document-id") != "FED_MPR_20260710":
        raise AssertionError("combined filter returned the wrong document")
    state = current_hash_state(page)
    if (
        state.get("publisher") != publisher
        or state.get("format") != "pdf"
        or state.get("text_route") != "pdf_text_layer"
        or state.get("year") != "2026"
    ):
        raise AssertionError(f"combined filter state missing from URL: {state}")

    page.reload(wait_until="networkidle")
    page.wait_for_function(
        "document.querySelectorAll('#documentTableBody tr').length === 1"
    )
    restored_controls = page.evaluate(
        """() => ({
          publisher: document.querySelector('#docPublisher').value,
          format: document.querySelector('#docFormat').value,
          route: document.querySelector('#docRoute').value,
          year: document.querySelector('#docYear').value,
        })"""
    )
    if restored_controls != {
        "publisher": publisher,
        "format": "pdf",
        "route": "pdf_text_layer",
        "year": "2026",
    }:
        raise AssertionError(f"reload did not restore filter controls: {restored_controls}")

    page.locator("#documentTableBody button").first.click()
    page.wait_for_timeout(20)
    selected_source = documents["FED_MPR_20260710"]
    if current_hash_state(page).get("doc") != "FED_MPR_20260710":
        raise AssertionError("selected document is missing from URL")
    if page.locator("#sourceInspector").is_hidden():
        raise AssertionError("row selection did not open source inspector")
    if page.locator("#contextSections").is_visible():
        raise AssertionError("generic context remained visible behind source inspector")
    inspector_text = page.locator("#sourceInspector").inner_text()
    for expected in (
        selected_source["title"],
        selected_source["publisher"],
        selected_source["document_id"],
        selected_source["publication_date"],
        selected_source["text_route"],
        selected_source["sha256"],
        str(block_counts[selected_source["document_id"]]),
    ):
        if expected not in inspector_text:
            raise AssertionError(f"source inspector missing {expected}")
    primary_link = page.locator("#sourceInspector .source-actions a").first.get_attribute(
        "href"
    )
    if primary_link != selected_source["direct_url"]:
        raise AssertionError("source inspector direct URL does not match manifest")

    page.reload(wait_until="networkidle")
    page.wait_for_function(
        "document.querySelectorAll('#documentTableBody tr.selected').length === 1"
    )
    if page.locator("#sourceInspector").is_hidden():
        raise AssertionError("selected source did not survive reload")
    if (
        page.locator("#docPublisher").input_value() != publisher
        or page.locator("#docFormat").input_value() != "pdf"
        or page.locator("#docYear").input_value() != "2026"
    ):
        raise AssertionError("filters did not survive selected-document reload")

    page.click("#docClearFilters")
    page.wait_for_timeout(20)
    if page.locator("#documentTableBody tr").count() != 16:
        raise AssertionError("clear filters did not restore full library after selection")
    if current_hash_state(page).get("doc") != "FED_MPR_20260710":
        raise AssertionError("clear filters dropped the still-visible selected document")

    default_available = page.evaluate(
        """() => [...document.querySelectorAll('#documentTableBody tr')].map(row => {
          const cells = row.querySelectorAll('td');
          return `${cells[3].querySelector('.cell-mono').textContent.trim()} ${cells[3].querySelector('.cell-sub').textContent.trim()}`;
        })"""
    )
    if default_available != sorted(default_available, reverse=True):
        raise AssertionError("default availability sort is not newest first")

    page.click('.sort-btn[data-sort="block_count"]')
    page.wait_for_timeout(20)
    descending_blocks = page.evaluate(
        """() => [...document.querySelectorAll('#documentTableBody .block-number')]
          .map(node => Number(node.textContent.trim()))"""
    )
    if descending_blocks != sorted(descending_blocks, reverse=True):
        raise AssertionError("block-count descending sort failed")
    if (
        page.locator('th:has(.sort-btn[data-sort="block_count"])').get_attribute(
            "aria-sort"
        )
        != "descending"
    ):
        raise AssertionError("descending aria-sort state is missing")
    if (
        current_hash_state(page).get("sort") != "block_count"
        or current_hash_state(page).get("dir") != "desc"
    ):
        raise AssertionError("sort state is missing from URL")
    page.click('.sort-btn[data-sort="block_count"]')
    page.wait_for_timeout(20)
    ascending_blocks = page.evaluate(
        """() => [...document.querySelectorAll('#documentTableBody .block-number')]
          .map(node => Number(node.textContent.trim()))"""
    )
    if ascending_blocks != sorted(ascending_blocks):
        raise AssertionError("block-count ascending sort failed")

    page.fill("#docSearch", "zzzz-no-public-source")
    page.wait_for_timeout(20)
    if (
        page.locator("#documentTableBody tr").count() != 0
        or page.locator("#docTableWrap").is_visible()
        or page.locator("#documentEmpty").is_hidden()
    ):
        raise AssertionError("empty search state did not replace the table")
    if "0 of 16 documents" not in page.locator("#documentResultStatus").inner_text():
        raise AssertionError("zero-result count is incorrect")
    if "没有匹配的公开文档" not in page.locator("#documentEmpty").inner_text():
        raise AssertionError("empty state copy is missing")
    page.click("#docEmptyClear")
    page.wait_for_timeout(20)
    if (
        page.locator("#documentTableBody tr").count() != 16
        or page.locator("#docTableWrap").is_hidden()
        or page.locator("#documentEmpty").is_visible()
        or page.locator("#docSearch").input_value() != ""
    ):
        raise AssertionError("empty-state reset action failed")

    first_button = page.locator("#documentTableBody button").first
    keyboard_id = first_button.get_attribute("data-open-document")
    first_button.focus()
    page.keyboard.press("Enter")
    page.wait_for_timeout(20)
    if (
        current_hash_state(page).get("doc") != keyboard_id
        or page.locator("#sourceInspector").is_hidden()
        or page.evaluate("document.activeElement?.dataset?.openDocument") != keyboard_id
    ):
        raise AssertionError("keyboard row selection or focus preservation failed")

    deep_link = (
        f"{URL}#/documents?publisher=European%20Central%20Bank&format=html&year=2025"
        "&sort=block_count&dir=asc&doc=ECB_FSR_202505"
    )
    page.goto(deep_link, wait_until="networkidle")
    page.wait_for_function(
        "document.querySelectorAll('#documentTableBody tr').length === 2"
    )
    deep_rows = page.evaluate(
        """() => [...document.querySelectorAll('#documentTableBody tr')]
          .map(row => row.dataset.documentId)"""
    )
    if deep_rows != ["ECB_FSR_202505", "ECB_FSR_202511"]:
        raise AssertionError(f"shared deep link failed: {deep_rows}")
    if (
        page.locator("#docPublisher").input_value() != "European Central Bank"
        or page.locator("#docFormat").input_value() != "html"
        or page.locator("#docYear").input_value() != "2025"
        or page.locator("#sourceInspector").is_hidden()
    ):
        raise AssertionError("shared deep link did not restore controls/inspector")
    if (
        page.locator(
            'th:has(.sort-btn[data-sort="block_count"])'
        ).get_attribute("aria-sort")
        != "ascending"
    ):
        raise AssertionError("shared deep link did not restore ascending sort")
    page.goto(f"{URL}#/documents", wait_until="networkidle")


def verify_evidence_browser(page, bundle: dict) -> None:
    rows = bundle["evidence"]["rows"]
    by_id = {row["excerpt_id"]: row for row in rows}
    if len(rows) != 77 or len(by_id) != 77:
        raise AssertionError("browser bundle does not expose 77 unique excerpts")

    def search_matches(query: str) -> list[dict]:
        tokens = query.lower().split()
        matches = []
        for row in rows:
            haystack = " ".join(
                [
                    row["quote"],
                    row["excerpt_id"],
                    row["document_id"],
                    row["publisher"],
                    row["source_title"],
                    row["block_id"],
                    row["locator"],
                    row["section_path"] or "",
                    row["format"],
                    row["text_route"],
                    *row["candidate_topics"],
                ]
            ).lower()
            if all(token in haystack for token in tokens):
                matches.append(row)
        return matches

    page.goto(f"{URL}#/evidence", wait_until="networkidle")
    page.wait_for_function(
        "document.querySelectorAll('#evidenceList .evidence-item').length === 77"
    )
    initial = page.evaluate(
        """() => [...document.querySelectorAll('#evidenceList .evidence-item')].map(item => ({
          id: item.dataset.excerptId,
          quote: item.querySelector('.evidence-quote').textContent.trim(),
          topics: [...item.querySelectorAll('.topic-tag')].map(node => node.textContent.trim()),
          confidence: item.querySelector('.confidence-tag').textContent.trim(),
          meta: item.querySelector('.evidence-meta').textContent.replace(/\\s+/g, ' ').trim(),
        }))"""
    )
    if len(initial) != 77 or {item["id"] for item in initial} != set(by_id):
        raise AssertionError("evidence browser does not render all 77 catalog rows")
    for item in initial:
        expected = by_id[item["id"]]
        if item["quote"] != expected["quote"]:
            raise AssertionError(f"quote mismatch for {item['id']}")
        if expected["document_id"] not in item["meta"] or expected["block_id"].split("_")[-1] not in item["meta"]:
            raise AssertionError(f"trace metadata missing from row {item['id']}")
        if expected["top_linked_confidence"] not in item["confidence"]:
            raise AssertionError(f"linked confidence missing from row {item['id']}")
    if "77 of 77 excerpts" not in page.locator("#evidenceResultStatus").inner_text():
        raise AssertionError("initial evidence count is incorrect")
    if page.locator("#evidenceEmpty").is_visible():
        raise AssertionError("evidence empty state visible with 77 rows")
    if "不代表 excerpt 分类准确率" not in page.locator(
        "#evidence-browser-pane .evidence-note-band"
    ).inner_text():
        raise AssertionError("persistent linked-confidence boundary is missing")

    search_query = "assessments will take into account"
    expected_search = search_matches(search_query)
    page.fill("#evidenceSearch", search_query)
    page.wait_for_timeout(20)
    if page.locator("#evidenceList .evidence-item").count() != len(expected_search):
        raise AssertionError("evidence quote search returned the wrong row count")
    if current_hash_state(page).get("q") != search_query:
        raise AssertionError("evidence search state missing from URL")
    page.click("#evidenceClearFilters")
    page.wait_for_timeout(20)
    if page.locator("#evidenceList .evidence-item").count() != 77:
        raise AssertionError("evidence clear filters did not restore 77 rows")

    document_id = "FED_FOMC_20250129"
    combined_expected = [
        row
        for row in rows
        if row["document_id"] == document_id
        and "rate_direction" in row["candidate_topics"]
        and row["publication_date"] == "2025-01-29"
        and row["top_linked_confidence"] == "high"
    ]
    if len(combined_expected) != 1:
        raise AssertionError("QA combined-filter fixture is not unique")
    combined_excerpt = combined_expected[0]
    page.select_option("#evidenceDocument", document_id)
    page.select_option("#evidenceTopic", "rate_direction")
    page.select_option("#evidenceDate", "2025-01-29")
    page.select_option("#evidenceConfidence", "high")
    page.wait_for_timeout(20)
    if page.locator("#evidenceList .evidence-item").count() != 1:
        raise AssertionError("combined evidence filters did not return one row")
    if (
        page.locator("#evidenceList .evidence-item").get_attribute("data-excerpt-id")
        != combined_excerpt["excerpt_id"]
    ):
        raise AssertionError("combined evidence filters returned the wrong excerpt")
    state = current_hash_state(page)
    if (
        state.get("document") != document_id
        or state.get("topic") != "rate_direction"
        or state.get("date") != "2025-01-29"
        or state.get("confidence") != "high"
    ):
        raise AssertionError(f"combined evidence filter state missing from URL: {state}")
    page.reload(wait_until="networkidle")
    page.wait_for_function(
        "document.querySelectorAll('#evidenceList .evidence-item').length === 1"
    )
    restored_controls = page.evaluate(
        """() => ({
          document: document.querySelector('#evidenceDocument').value,
          topic: document.querySelector('#evidenceTopic').value,
          date: document.querySelector('#evidenceDate').value,
          confidence: document.querySelector('#evidenceConfidence').value,
        })"""
    )
    if restored_controls != {
        "document": document_id,
        "topic": "rate_direction",
        "date": "2025-01-29",
        "confidence": "high",
    }:
        raise AssertionError(f"reload did not restore evidence filters: {restored_controls}")

    page.locator("#evidenceList .evidence-select").first.click()
    page.wait_for_timeout(25)
    if current_hash_state(page).get("excerpt") != combined_excerpt["excerpt_id"]:
        raise AssertionError("selected excerpt missing from URL")
    if (
        page.locator("#evidenceInspector").is_hidden()
        or page.locator("#sourceInspector").is_visible()
        or page.locator("#contextSections").is_visible()
        or page.locator("#inspectorTitle").text_content() != "Evidence inspector"
    ):
        raise AssertionError("evidence inspector visibility state failed")
    inspector_text = page.locator("#evidenceInspector").inner_text()
    for expected_text in (
        combined_excerpt["excerpt_id"],
        combined_excerpt["quote"],
        combined_excerpt["document_id"],
        combined_excerpt["source_title"],
        combined_excerpt["block_id"],
        combined_excerpt["locator"],
        combined_excerpt["quote_sha256"],
        combined_excerpt["document_sha256"],
        "candidate_unreviewed",
        "not_started_day4_scope",
        "Rate direction · high",
    ):
        if expected_text not in inspector_text:
            raise AssertionError(f"evidence inspector missing: {expected_text}")
    source_link = page.locator("#evidenceInspector .inspector-actions a").first.get_attribute(
        "href"
    )
    if source_link != combined_excerpt["source_url"]:
        raise AssertionError("evidence inspector source URL mismatch")
    internal_doc_link = page.locator("#evidenceInspector .inspector-actions a").nth(
        1
    ).get_attribute("href")
    if internal_doc_link != f"#/documents?doc={document_id}":
        raise AssertionError("evidence inspector document deep link mismatch")

    page.click("#evidenceCopyLink")
    page.wait_for_function(
        "document.querySelector('#evidenceCopyStatus').textContent.includes('已复制')"
    )
    copied_link = page.evaluate("navigator.clipboard.readText()")
    if copied_link != page.evaluate("location.href"):
        raise AssertionError("copy evidence link did not copy the current deep link")
    page.reload(wait_until="networkidle")
    page.wait_for_function(
        "document.querySelector('#evidenceInspector').hidden === false"
    )
    if (
        page.locator("#evidenceDocument").input_value() != document_id
        or page.locator("#evidenceTopic").input_value() != "rate_direction"
        or page.locator("#evidenceConfidence").input_value() != "high"
        or current_hash_state(page).get("excerpt") != combined_excerpt["excerpt_id"]
    ):
        raise AssertionError("selected excerpt did not survive reload")

    page.click("#evidenceClearFilters")
    page.wait_for_timeout(20)
    if page.locator("#evidenceList .evidence-item").count() != 77:
        raise AssertionError("clear evidence filters did not restore full catalog")

    page.select_option("#evidenceConfidence", "low")
    page.wait_for_timeout(20)
    low_expected = [row for row in rows if row["top_linked_confidence"] == "low"]
    if page.locator("#evidenceList .evidence-item").count() != len(low_expected):
        raise AssertionError("low linked-confidence filter count failed")
    page.click("#evidenceClearFilters")
    page.wait_for_timeout(20)

    page.select_option("#evidenceTopic", "risk_appetite")
    page.wait_for_timeout(20)
    risk_expected = [row for row in rows if "risk_appetite" in row["candidate_topics"]]
    if page.locator("#evidenceList .evidence-item").count() != len(risk_expected):
        raise AssertionError("candidate-field filter count failed")
    page.click("#evidenceClearFilters")
    page.wait_for_timeout(20)

    page.select_option("#evidenceDate", "2026-11-18")
    page.wait_for_timeout(20)
    date_expected = [row for row in rows if row["publication_date"] == "2026-11-18"]
    if page.locator("#evidenceList .evidence-item").count() != len(date_expected):
        raise AssertionError("publication-date filter count failed")
    page.click("#evidenceClearFilters")
    page.wait_for_timeout(20)

    page.select_option("#evidenceSort", "oldest")
    page.wait_for_timeout(20)
    oldest_dates = page.evaluate(
        """() => [...document.querySelectorAll('#evidenceList .evidence-item')]
          .map(item => item.querySelector('.evidence-meta').textContent.match(/\\d{4}-\\d{2}-\\d{2}/)?.[0] || '')"""
    )
    if oldest_dates != sorted(oldest_dates) or current_hash_state(page).get("sort") != "oldest":
        raise AssertionError("evidence oldest-first sort failed")
    page.select_option("#evidenceSort", "confidence")
    page.wait_for_timeout(20)
    confidence_classes = page.evaluate(
        """() => [...document.querySelectorAll('#evidenceList .evidence-item .confidence-tag')]
          .map(node => [...node.classList].find(name => ['high','medium','low'].includes(name)))"""
    )
    rank = {"high": 3, "medium": 2, "low": 1}
    ranks = [rank[value] for value in confidence_classes]
    if ranks != sorted(ranks, reverse=True):
        raise AssertionError("evidence linked-confidence sort failed")
    page.goto(f"{URL}#/evidence", wait_until="networkidle")
    page.wait_for_function(
        "document.querySelectorAll('#evidenceList .evidence-item').length === 77"
    )

    page.fill("#evidenceSearch", "zzzz-no-evidence")
    page.wait_for_timeout(20)
    if (
        page.locator("#evidenceList .evidence-item").count() != 0
        or page.locator("#evidenceList").is_visible()
        or page.locator("#evidenceEmpty").is_hidden()
    ):
        raise AssertionError("evidence empty state did not replace the list")
    if "0 of 77 excerpts" not in page.locator("#evidenceResultStatus").inner_text():
        raise AssertionError("zero-result evidence count is incorrect")
    page.click("#evidenceEmptyClear")
    page.wait_for_timeout(20)
    if (
        page.locator("#evidenceList .evidence-item").count() != 77
        or page.locator("#evidenceList").is_hidden()
        or page.locator("#evidenceEmpty").is_visible()
    ):
        raise AssertionError("evidence empty-state reset action failed")

    evidence_ids = page.evaluate(
        """() => [...document.querySelectorAll('#evidenceList .evidence-select')]
          .map(node => node.dataset.openExcerpt)"""
    )
    first_button = page.locator("#evidenceList .evidence-select").first
    first_button.focus()
    page.keyboard.press("Enter")
    page.wait_for_timeout(20)
    if (
        current_hash_state(page).get("excerpt") != evidence_ids[0]
        or page.locator("#evidenceInspector").is_hidden()
        or page.evaluate("document.activeElement?.dataset?.openExcerpt") != evidence_ids[0]
    ):
        raise AssertionError("keyboard Enter selection failed for evidence")
    page.keyboard.press("ArrowDown")
    page.wait_for_timeout(20)
    if (
        current_hash_state(page).get("excerpt") != evidence_ids[1]
        or page.evaluate("document.activeElement?.dataset?.openExcerpt") != evidence_ids[1]
    ):
        raise AssertionError("keyboard ArrowDown selection failed for evidence")

    deep_row = next(row for row in rows if len(row["candidate_topics"]) >= 2)
    deep_topic = deep_row["candidate_topics"][0]
    deep_params = {
        "document": deep_row["document_id"],
        "topic": deep_topic,
        "date": deep_row["publication_date"],
        "confidence": deep_row["top_linked_confidence"],
        "excerpt": deep_row["excerpt_id"],
    }
    deep_expected = [
        row
        for row in rows
        if row["document_id"] == deep_params["document"]
        and deep_topic in row["candidate_topics"]
        and row["publication_date"] == deep_params["date"]
        and row["top_linked_confidence"] == deep_params["confidence"]
    ]
    deep_link = f"{URL}#/evidence?{urlencode(deep_params)}"
    page.goto(deep_link, wait_until="networkidle")
    page.wait_for_function(
        f"document.querySelectorAll('#evidenceList .evidence-item').length === {len(deep_expected)}"
    )
    if (
        page.locator("#evidenceDocument").input_value() != deep_params["document"]
        or page.locator("#evidenceTopic").input_value() != deep_topic
        or page.locator("#evidenceDate").input_value() != deep_params["date"]
        or page.locator("#evidenceConfidence").input_value() != deep_params["confidence"]
        or page.locator("#evidenceInspector").is_hidden()
        or page.locator("#evidenceList .evidence-item.selected").get_attribute(
            "data-excerpt-id"
        )
        != deep_params["excerpt"]
    ):
        raise AssertionError("shared evidence deep link did not restore state")
    page.goto(f"{URL}#/evidence", wait_until="networkidle")


def verify_quality_matrix(page, bundle: dict) -> None:
    quality = bundle["quality"]
    matrix_rows = quality["matrix"]["rows"]
    comparisons = quality["comparisons"]
    reconciliation = quality["matrix"]["reconciliation"]
    if reconciliation != {
        "documents": 16,
        "fields": 5,
        "comparisons": 80,
        "agreements": 24,
        "expectedAgreements": 24,
        "delta": 0,
    }:
        raise AssertionError(f"matrix reconciliation is invalid: {reconciliation}")

    def matches(item: dict, outcome="all", error="", confidence="") -> bool:
        if outcome == "agree" and not item["label_matches"]:
            return False
        if outcome == "differ" and item["label_matches"]:
            return False
        if error and item["error_category"] != error:
            return False
        if confidence and item["reference_confidence"] != confidence:
            return False
        return True

    def expected_state(outcome="all", error="", confidence="") -> tuple[int, int]:
        filtered = [
            item
            for item in comparisons
            if matches(item, outcome, error, confidence)
        ]
        visible_documents = {
            item["document_id"] for item in filtered
        }
        return len(filtered), len(visible_documents)

    page.goto(f"{URL}#/evidence", wait_until="networkidle")
    page.click('.mode-tab[data-evidence-mode="matrix"]')
    page.wait_for_function(
        "document.querySelectorAll('#matrixBody .matrix-cell-btn').length === 80"
    )
    if (
        current_hash_state(page).get("mode") != "matrix"
        or page.locator("#evidence-browser-pane").is_visible()
        or page.locator("#quality-matrix-pane").is_hidden()
        or page.locator('.mode-tab[data-evidence-mode="matrix"]').get_attribute(
            "aria-current"
        )
        != "page"
    ):
        raise AssertionError("matrix mode switch or active state failed")

    initial = page.evaluate(
        """() => [...document.querySelectorAll('#matrixBody .matrix-cell-btn')].map(button => ({
          id: button.dataset.comparisonId,
          state: button.querySelector('.matrix-state-line span:last-child').textContent.trim(),
          hasIcon: Boolean(button.querySelector('.matrix-state-icon svg')),
          ariaLabel: button.getAttribute('aria-label'),
          baseline: button.querySelector('.matrix-side.baseline strong').textContent.trim(),
          reference: button.querySelector('.matrix-side.reference strong').textContent.trim(),
        }))"""
    )
    if len(initial) != 80 or len({item["id"] for item in initial}) != 80:
        raise AssertionError("matrix does not render 80 unique cells")
    if any(not item["hasIcon"] or not item["state"] or not item["ariaLabel"] for item in initial):
        raise AssertionError("matrix cell lacks text+icon accessible state")
    state_counts = {}
    for item in initial:
        state_counts[item["state"]] = state_counts.get(item["state"], 0) + 1
    expected_state_counts = {
        "Agreement": 24,
        "Conflict": 5,
        "Baseline abstained": 45,
        "Abstention mismatch": 6,
    }
    if state_counts != expected_state_counts:
        raise AssertionError(f"matrix state counts do not reconcile: {state_counts}")
    if (
        page.locator("#matrixBody tr[data-matrix-document]").count() != 16
        or page.locator("#matrixHeadRow th").count() != 6
        or any(
            page.locator("#matrixBody tr[data-matrix-document]").nth(index).locator(
                ".matrix-cell-btn"
            ).count()
            != 5
            for index in range(16)
        )
    ):
        raise AssertionError("matrix is not 16×5")
    if "80 of 80 comparisons · 16 of 16 documents" not in page.locator(
        "#qualityResultStatus"
    ).inner_text():
        raise AssertionError("initial matrix result count is incorrect")
    warning = page.locator("#quality-matrix-pane .evidence-note-band").inner_text()
    if (
        "Comparison, not model accuracy." not in warning
        or "不是独立人工 gold" not in warning
    ):
        raise AssertionError("persistent non-human matrix warning is missing")

    agree_count, agree_docs = expected_state(outcome="agree")
    page.select_option("#matrixOutcome", "agree")
    page.wait_for_timeout(20)
    if (
        page.locator("#matrixBody .matrix-cell-btn").count() != agree_count
        or page.locator("#matrixBody tr[data-matrix-document]").count() != agree_docs
        or current_hash_state(page).get("outcome") != "agree"
    ):
        raise AssertionError("agreement filter failed")
    page.click("#matrixClearFilters")
    page.wait_for_timeout(20)
    if page.locator("#matrixBody .matrix-cell-btn").count() != 80:
        raise AssertionError("matrix clear filters did not restore 80 cells")

    conflict_count, conflict_docs = expected_state(
        outcome="differ", error="conflicting_specific_labels"
    )
    page.select_option("#matrixError", "conflicting_specific_labels")
    page.wait_for_timeout(20)
    if (
        page.locator("#matrixBody .matrix-cell-btn").count() != conflict_count
        or page.locator("#matrixBody tr[data-matrix-document]").count() != conflict_docs
        or current_hash_state(page).get("error") != "conflicting_specific_labels"
        or current_hash_state(page).get("outcome") != "differ"
    ):
        raise AssertionError("error-category filter failed")
    page.select_option("#matrixConfidence", "low")
    page.wait_for_timeout(20)
    if (
        page.locator("#matrixBody .matrix-cell-btn").count() != 0
        or page.locator("#matrixTableWrap").is_visible()
        or page.locator("#matrixEmpty").is_hidden()
        or "0 of 80 comparisons" not in page.locator("#qualityResultStatus").inner_text()
    ):
        raise AssertionError("matrix empty state failed")
    page.click("#matrixEmptyClear")
    page.wait_for_timeout(20)
    if page.locator("#matrixBody .matrix-cell-btn").count() != 80:
        raise AssertionError("matrix empty-state reset failed")

    high_count, _ = expected_state(confidence="high")
    page.select_option("#matrixConfidence", "high")
    page.wait_for_timeout(20)
    if (
        page.locator("#matrixBody .matrix-cell-btn").count() != high_count
        or current_hash_state(page).get("confidence") != "high"
    ):
        raise AssertionError("reference-confidence filter failed")
    page.click("#matrixClearFilters")
    page.wait_for_timeout(20)

    combined_count, _ = expected_state(
        outcome="differ",
        error="baseline_abstention_missed_reference_label",
        confidence="medium",
    )
    page.select_option("#matrixOutcome", "differ")
    page.select_option("#matrixError", "baseline_abstention_missed_reference_label")
    page.select_option("#matrixConfidence", "medium")
    page.wait_for_timeout(20)
    if page.locator("#matrixBody .matrix-cell-btn").count() != combined_count:
        raise AssertionError("combined matrix filters failed")
    page.click("#matrixClearFilters")
    page.wait_for_timeout(20)

    comparison_id = "BOC_MPR_20250129|horizon"
    selected_comparison = next(
        item for item in comparisons if item["comparison_id"] == comparison_id
    )
    page.locator(
        f'.matrix-cell-btn[data-comparison-id="{comparison_id}"]'
    ).click()
    page.wait_for_timeout(25)
    if (
        current_hash_state(page).get("cell") != comparison_id
        or page.locator("#qualityInspector").is_hidden()
        or page.locator("#sourceInspector").is_visible()
        or page.locator("#evidenceInspector").is_visible()
        or page.locator("#contextSections").is_visible()
        or page.locator("#inspectorTitle").text_content() != "Quality comparison"
    ):
        raise AssertionError("matrix cell did not open quality inspector")
    inspector_text = page.locator("#qualityInspector").text_content()
    for expected_text in (
        "Deterministic baseline",
        "Provisional reference · non-human",
        "Conflict",
        "0–3 months",
        "Over 12 months",
        selected_comparison["reference_rationale"],
        "conflicting_specific_labels",
        "不是 accuracy",
        "非独立人工 gold",
    ):
        if expected_text not in inspector_text:
            raise AssertionError(f"quality inspector missing: {expected_text}")
    baseline_evidence_text = page.locator(
        "#qualityInspector .compare-card.baseline .compare-evidence"
    ).text_content()
    reference_evidence_text = page.locator(
        "#qualityInspector .compare-card.reference .compare-evidence"
    ).text_content()
    if (
        selected_comparison["baseline_evidence"][0]["quote"]
        not in baseline_evidence_text
        or selected_comparison["baseline_evidence"][0]["locator"]
        not in baseline_evidence_text
        or selected_comparison["reference_evidence"][0]["quote"]
        not in reference_evidence_text
        or selected_comparison["reference_evidence"][0]["locator"]
        not in reference_evidence_text
    ):
        raise AssertionError("quality inspector did not show both evidence sets")
    baseline_link = page.locator(
        "#qualityInspector .compare-card.baseline .compare-link"
    ).first.get_attribute("href")
    if baseline_link != "#/evidence?excerpt=BOC_MPR_20250129_E04":
        raise AssertionError("quality inspector baseline excerpt link is invalid")

    page.select_option("#matrixError", "conflicting_specific_labels")
    page.select_option("#matrixConfidence", "medium")
    page.wait_for_timeout(20)
    page.reload(wait_until="networkidle")
    page.wait_for_function(
        "document.querySelector('#qualityInspector').hidden === false"
    )
    if (
        page.locator("#matrixOutcome").input_value() != "differ"
        or page.locator("#matrixError").input_value()
        != "conflicting_specific_labels"
        or page.locator("#matrixConfidence").input_value() != "medium"
        or current_hash_state(page).get("cell") != comparison_id
        or page.locator(
            f'.matrix-cell-btn[data-comparison-id="{comparison_id}"]'
        ).get_attribute("aria-pressed")
        != "true"
    ):
        raise AssertionError("matrix filters and selected cell did not survive reload")

    page.click("#matrixClearFilters")
    page.wait_for_timeout(20)
    matrix_ids = page.evaluate(
        """() => [...document.querySelectorAll('#matrixBody .matrix-cell-btn')]
          .map(button => button.dataset.comparisonId)"""
    )
    first_button = page.locator("#matrixBody .matrix-cell-btn").first
    first_button.focus()
    page.keyboard.press("Enter")
    page.wait_for_timeout(20)
    if (
        current_hash_state(page).get("cell") != matrix_ids[0]
        or page.evaluate("document.activeElement?.dataset?.comparisonId") != matrix_ids[0]
    ):
        raise AssertionError("matrix Enter selection failed")
    page.keyboard.press("ArrowRight")
    page.wait_for_timeout(20)
    if (
        current_hash_state(page).get("cell") != matrix_ids[1]
        or page.evaluate("document.activeElement?.dataset?.comparisonId") != matrix_ids[1]
    ):
        raise AssertionError("matrix ArrowRight navigation failed")
    page.keyboard.press("ArrowDown")
    page.wait_for_timeout(20)
    if (
        page.evaluate("document.activeElement?.dataset?.field")
        != "inflation_focus"
        or page.evaluate("document.activeElement?.closest('tr')?.dataset?.matrixDocument")
        != "FED_MPR_20250620"
    ):
        raise AssertionError("matrix ArrowDown navigation failed")

    deep_link = (
        f"{URL}#/evidence?mode=matrix&outcome=differ"
        "&error=conflicting_specific_labels&confidence=medium"
        "&cell=BOC_MPR_20250129%7Chorizon"
    )
    page.goto(deep_link, wait_until="networkidle")
    page.wait_for_function(
        "document.querySelector('#qualityInspector').hidden === false"
    )
    if (
        page.locator("#matrixError").input_value() != "conflicting_specific_labels"
        or page.locator("#matrixConfidence").input_value() != "medium"
        or page.locator("#qualityInspector").is_hidden()
        or current_hash_state(page).get("cell") != comparison_id
    ):
        raise AssertionError("shared matrix deep link did not restore state")
    page.click('.mode-tab[data-evidence-mode="excerpts"]')
    page.wait_for_function(
        "document.querySelectorAll('#evidenceList .evidence-item').length === 77"
    )
    if page.locator("#quality-matrix-pane").is_visible():
        raise AssertionError("matrix pane remained visible after switching to excerpts")
    page.click('.mode-tab[data-evidence-mode="matrix"]')
    page.wait_for_function(
        "document.querySelectorAll('#matrixBody .matrix-cell-btn').length === 80"
    )


def build_review_fixture(bundle: dict) -> tuple[dict, str]:
    document_id = "FED_FOMC_20250129"
    field = "market_stance"
    excerpt = next(
        row
        for row in bundle["evidence"]["rows"]
        if row["document_id"] == document_id and field in row["candidate_topics"]
    )
    task_id = f"{document_id}|{field}"
    timestamp = "2026-12-25T10:00:00Z"
    draft = {
        "schema_version": "manual-review-store-v1",
        "task_id": task_id,
        "document_id": document_id,
        "field": field,
        "reviewer_id": "presentation-reviewer",
        "label": "risk_on",
        "confidence": "medium",
        "is_abstention": False,
        "abstention_reason": "",
        "rationale": "Economic activity expanded at a solid pace and labour conditions remained solid.",
        "evidence_ids": [excerpt["excerpt_id"]],
        "notes": "Fixture for responsive QA of a locally reviewed draft.",
        "independent_review_confirmed": True,
        "human_reviewed": True,
        "reviewed_at_utc": timestamp,
        "last_validated_at_utc": timestamp,
        "updated_at_utc": timestamp,
    }
    store = {
        "schema_version": "manual-review-store-v1",
        "reviewer_id": "presentation-reviewer",
        "drafts": {task_id: draft},
    }
    return store, f"#/evidence?mode=review&task={task_id.replace('|', '%7C')}"


def assert_valid_review_export(exported: dict) -> None:
    schema = json.loads(
        (ROOT / "schemas" / "manual_review_export.schema.json").read_text(
            encoding="utf-8"
        )
    )
    errors = sorted(Draft202012Validator(schema).iter_errors(exported), key=str)
    if errors:
        raise AssertionError(f"manual review export failed schema: {errors}")


def verify_review_workspace(page, bundle: dict) -> None:
    document_id = "FED_FOMC_20250129"
    field = "market_stance"
    task_id = f"{document_id}|{field}"
    document_excerpts = sorted(
        row["excerpt_id"]
        for row in bundle["evidence"]["rows"]
        if row["document_id"] == document_id
    )
    primary_excerpt = next(
        row["excerpt_id"]
        for row in bundle["evidence"]["rows"]
        if row["document_id"] == document_id and field in row["candidate_topics"]
    )
    extra_excerpts = [item for item in document_excerpts if item != primary_excerpt][:3]
    document = next(
        item for item in bundle["sources"]["rows"] if item["document_id"] == document_id
    )
    evidence_meta = bundle["evidence"]

    page.goto(f"{URL}#/evidence", wait_until="networkidle")
    page.click('.mode-tab[data-evidence-mode="review"]')
    page.wait_for_function(
        "document.querySelector('#review-draft-pane').hidden === false"
    )
    if (
        current_hash_state(page).get("mode") != "review"
        or page.locator("#evidence-browser-pane").is_visible()
        or page.locator("#quality-matrix-pane").is_visible()
        or page.locator("#review-draft-pane").is_hidden()
        or page.locator('.mode-tab[data-evidence-mode="review"]').get_attribute(
            "aria-current"
        )
        != "page"
    ):
        raise AssertionError("review draft mode switch failed")
    if (
        page.locator("#reviewSavedCount").inner_text() != "0"
        or page.locator("#reviewHumanCount").inner_text() != "0"
        or "Task 1 of 80 · Blank draft" not in page.locator("#reviewTaskStatus").inner_text()
        or not page.locator("#reviewPrevious").is_disabled()
        or page.locator("#reviewNext").is_disabled()
    ):
        raise AssertionError("blank review task state is incorrect")
    if page.locator("#reviewReviewer").input_value() != "":
        raise AssertionError("reviewer identity should start blank")
    initial_labels = page.eval_on_selector(
        "#reviewLabel", "el => [...el.options].map(option => option.value)"
    )
    if initial_labels != ["", "risk_on", "neutral", "risk_off", "mixed"]:
        raise AssertionError(f"market-stance controlled labels failed: {initial_labels}")
    if (
        page.locator("#reviewLabel").input_value() != ""
        or page.locator("#reviewEvidenceList [data-review-evidence]").count() != 5
        or page.locator("#reviewEvidenceList input:checked").count() != 0
    ):
        raise AssertionError("review draft was prefilled or evidence list is incomplete")
    if "not copied into this form" not in page.locator("#reviewInspector").inner_text():
        raise AssertionError("blank-draft non-prefill boundary is missing")

    page.click("#reviewNext")
    page.wait_for_timeout(20)
    if current_hash_state(page).get("task") != f"{document_id}|inflation_focus":
        raise AssertionError("review next-task navigation failed")
    inflation_labels = page.eval_on_selector(
        "#reviewLabel", "el => [...el.options].map(option => option.value)"
    )
    if inflation_labels != ["", "above_target", "near_target", "below_target", "mixed"]:
        raise AssertionError(f"field-specific labels failed: {inflation_labels}")
    if page.locator("#reviewPrevious").is_disabled():
        raise AssertionError("review previous button should be enabled on task 2")

    page.goto(f"{URL}#/evidence?mode=review&task={task_id.replace('|', '%7C')}", wait_until="networkidle")
    page.click("#reviewExportButton")
    validation_text = page.locator("#reviewValidationSummary").inner_text()
    if (
        page.locator("#reviewValidationSummary").is_hidden()
        or "Enter a reviewer identity" not in validation_text
        or "Choose a controlled label" not in validation_text
        or "Export blocked" not in page.locator("#reviewActionStatus").inner_text()
    ):
        raise AssertionError("invalid draft export was not blocked with errors")

    page.check("#reviewAbstention")
    page.wait_for_timeout(20)
    abstention_labels = page.eval_on_selector(
        "#reviewLabel", "el => [...el.options].map(option => option.value)"
    )
    if (
        abstention_labels != ["", "unclear", "not_mentioned"]
        or page.locator("#reviewAbstentionField").is_hidden()
        or page.locator("#reviewAbstentionReason").is_disabled()
    ):
        raise AssertionError("abstention controls were not restricted correctly")
    page.uncheck("#reviewAbstention")
    page.wait_for_timeout(20)
    if (
        page.locator("#reviewAbstentionField").is_visible()
        or not page.locator("#reviewAbstentionReason").is_disabled()
        or page.locator("#reviewLabel").input_value() != ""
    ):
        raise AssertionError("leaving abstention did not restore controlled-label state")

    rationale = (
        "Economic activity expanded at a solid pace and labour conditions remained solid."
    )
    page.fill("#reviewReviewer", "qa-reviewer-01")
    page.select_option("#reviewLabel", "risk_on")
    page.select_option("#reviewConfidence", "medium")
    page.fill("#reviewRationale", rationale)
    page.fill("#reviewNotes", "Manual QA draft based on the public statement.")
    page.check(f'[data-review-evidence="{primary_excerpt}"]')
    page.check(f'[data-review-evidence="{extra_excerpts[0]}"]')
    page.check(f'[data-review-evidence="{extra_excerpts[1]}"]')
    if page.locator("#reviewEvidenceList input:checked").count() != 3:
        raise AssertionError("review evidence selection did not reach 3 items")
    page.locator(f'[data-review-evidence="{extra_excerpts[2]}"]').click()
    page.wait_for_timeout(20)
    if (
        page.locator("#reviewEvidenceList input:checked").count() != 3
        or page.locator(f'[data-review-evidence="{extra_excerpts[2]}"]').is_checked()
        or "At most 3" not in page.locator("#reviewEvidenceFeedback").inner_text()
    ):
        raise AssertionError("review evidence maximum was not enforced")
    page.uncheck(f'[data-review-evidence="{extra_excerpts[0]}"]')
    page.uncheck(f'[data-review-evidence="{extra_excerpts[1]}"]')
    if (
        page.locator("#reviewEvidenceList input:checked").count() != 1
        or page.locator("#reviewEvidenceCount").inner_text() != "1 / 3 selected"
    ):
        raise AssertionError("review evidence selection did not reduce to 1")

    page.click("#reviewMarkButton")
    gate_text = page.locator("#reviewValidationSummary").inner_text()
    if (
        "Check the independent-review confirmation" not in gate_text
        or page.locator("#reviewHumanCount").inner_text() != "0"
        or "Local draft" not in page.locator("#reviewDraftBadge").inner_text()
    ):
        raise AssertionError("human-reviewed gate was bypassed without confirmation")

    page.check("#reviewIndependentFlag")
    page.click("#reviewValidateButton")
    page.wait_for_timeout(20)
    if (
        "Draft valid" not in page.locator("#reviewValidationSummary").inner_text()
        or "Validated draft" not in page.locator("#reviewDraftBadge").inner_text()
        or page.locator("#reviewHumanCount").inner_text() != "0"
        or page.locator("#reviewSavedCount").inner_text() != "1"
    ):
        raise AssertionError("validated draft state is incorrect")

    page.reload(wait_until="networkidle")
    page.wait_for_function(
        "document.querySelector('#reviewLabel').value === 'risk_on'"
    )
    if (
        page.locator("#reviewReviewer").input_value() != "qa-reviewer-01"
        or page.locator("#reviewConfidence").input_value() != "medium"
        or page.locator("#reviewRationale").input_value() != rationale
        or not page.locator("#reviewIndependentFlag").is_checked()
        or page.locator("#reviewEvidenceList input:checked").count() != 1
        or not page.locator(f'[data-review-evidence="{primary_excerpt}"]').is_checked()
        or page.locator("#reviewHumanCount").inner_text() != "0"
    ):
        raise AssertionError("local review draft did not survive reload")

    page.click("#reviewMarkButton")
    page.wait_for_timeout(20)
    if (
        "Human reviewed · local" not in page.locator("#reviewDraftBadge").inner_text()
        or page.locator("#reviewHumanCount").inner_text() != "1"
        or "marked human reviewed" not in page.locator("#reviewActionStatus").inner_text()
    ):
        raise AssertionError("explicit human-reviewed action failed")

    with page.expect_download() as download_info:
        page.click("#reviewExportButton")
    download = download_info.value
    human_path = OUTPUT / "manual-review-human.json"
    download.save_as(human_path)
    if download.suggested_filename != (
        "dsl-manual-review_FED_FOMC_20250129_market_stance_human_reviewed.json"
    ):
        raise AssertionError(f"unexpected human export filename: {download.suggested_filename}")
    human_export = json.loads(human_path.read_text(encoding="utf-8"))
    assert_valid_review_export(human_export)
    if (
        human_export["schema_version"] != "manual-review-export-v1"
        or human_export["reviewer_id"] != "qa-reviewer-01"
        or human_export["document_id"] != document_id
        or human_export["field"] != field
        or human_export["decision"]["label"] != "risk_on"
        or human_export["decision"]["confidence"] != "medium"
        or human_export["decision"]["is_abstention"] is not False
        or human_export["decision"]["abstention_reason"] is not None
        or human_export["decision"]["rationale"] != rationale
        or [item["excerpt_id"] for item in human_export["decision"]["evidence"]]
        != [primary_excerpt]
        or human_export["review_status"] != "human_reviewed"
        or human_export["human_reviewed"] is not True
        or human_export["independent_review_confirmed"] is not True
        or not human_export["reviewed_at_utc"]
        or human_export["direct_trade_instruction"] is not False
        or human_export["provenance"]["source_document_sha256"] != document["sha256"]
        or human_export["provenance"]["evidence_catalog_version"]
        != evidence_meta["schemaVersion"]
        or human_export["provenance"]["source_manifest_sha256"]
        != evidence_meta["sourceManifestSha256"]
    ):
        raise AssertionError(f"human-reviewed export content mismatch: {human_export}")

    page.fill("#reviewRationale", rationale + " Updated after export.")
    page.wait_for_timeout(20)
    stored_store = page.evaluate(
        "key => JSON.parse(localStorage.getItem(key))",
        "documentSignalLab.manualReview.v1",
    )
    stored_draft = stored_store["drafts"][task_id]
    if (
        "Local draft" not in page.locator("#reviewDraftBadge").inner_text()
        or page.locator("#reviewHumanCount").inner_text() != "0"
        or stored_draft["human_reviewed"] is not False
        or stored_draft["reviewed_at_utc"] is not None
    ):
        raise AssertionError("editing a human-reviewed draft did not reset its status")

    with page.expect_download() as download_info:
        page.click("#reviewExportButton")
    draft_download = download_info.value
    draft_path = OUTPUT / "manual-review-draft.json"
    draft_download.save_as(draft_path)
    if draft_download.suggested_filename != (
        "dsl-manual-review_FED_FOMC_20250129_market_stance_draft.json"
    ):
        raise AssertionError("unexpected draft export filename")
    draft_export = json.loads(draft_path.read_text(encoding="utf-8"))
    assert_valid_review_export(draft_export)
    if (
        draft_export["review_status"] != "draft"
        or draft_export["human_reviewed"] is not False
        or draft_export["reviewed_at_utc"] is not None
        or draft_export["independent_review_confirmed"] is not True
    ):
        raise AssertionError("post-edit draft export incorrectly retained human status")

    abstention_task = f"{document_id}|risk_appetite"
    page.goto(
        f"{URL}#/evidence?mode=review&task={abstention_task.replace('|', '%7C')}",
        wait_until="networkidle",
    )
    page.fill("#reviewReviewer", "qa-reviewer-01")
    page.check("#reviewAbstention")
    page.select_option("#reviewLabel", "not_mentioned")
    page.select_option("#reviewConfidence", "medium")
    page.fill(
        "#reviewAbstentionReason",
        "The statement does not state a portfolio risk-appetite preference.",
    )
    page.fill(
        "#reviewRationale",
        "The statement discusses economic and policy risks but gives no portfolio risk-appetite instruction.",
    )
    page.click("#reviewValidateButton")
    page.wait_for_timeout(20)
    if (
        "Draft valid" not in page.locator("#reviewValidationSummary").inner_text()
        or page.locator("#reviewEvidenceList input:checked").count() != 0
    ):
        raise AssertionError("zero-evidence abstention draft did not validate")
    with page.expect_download() as download_info:
        page.click("#reviewExportButton")
    abstention_download = download_info.value
    abstention_path = OUTPUT / "manual-review-abstention.json"
    abstention_download.save_as(abstention_path)
    abstention_export = json.loads(abstention_path.read_text(encoding="utf-8"))
    assert_valid_review_export(abstention_export)
    if (
        abstention_export["decision"]["is_abstention"] is not True
        or abstention_export["decision"]["label"] != "not_mentioned"
        or not abstention_export["decision"]["abstention_reason"]
        or abstention_export["decision"]["evidence"] != []
        or abstention_export["review_status"] != "draft"
    ):
        raise AssertionError("abstention export content mismatch")
    if page.locator("#reviewSavedCount").inner_text() != "2":
        raise AssertionError("saved draft count did not reconcile")
    page.evaluate(
        "key => localStorage.removeItem(key)",
        "documentSignalLab.manualReview.v1",
    )
    page.goto(f"{URL}#/evidence?mode=review", wait_until="networkidle")


def main() -> None:
    manifest = json.loads(
        (ROOT / "data_sources" / "manifest.json").read_text(encoding="utf-8")
    )
    extraction = json.loads(
        (ROOT / "data_sources" / "text_extraction_manifest.json").read_text(
            encoding="utf-8"
        )
    )
    bundle_text = (ROOT / "site" / "data.js").read_text(encoding="utf-8")
    bundle = json.loads(
        bundle_text[len("window.DSL_DATA = ") :].strip().removesuffix(";")
    )
    review_fixture_store, review_fixture_hash = build_review_fixture(bundle)
    server = subprocess.Popen(
        [sys.executable, "-m", "http.server", str(PORT), "--bind", "127.0.0.1"],
        cwd=ROOT,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    errors = []
    reports = []
    try:
        wait_for(URL)
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(channel="chrome", headless=True)
            for name, width, height in (
                ("desktop", 1440, 1000),
                ("laptop", 1024, 900),
                ("tablet", 768, 900),
                ("mobile-large", 390, 844),
                ("mobile-small", 375, 812),
                ("mobile-landscape", 812, 375),
            ):
                context = browser.new_context(
                    viewport={"width": width, "height": height},
                    permissions=["clipboard-read", "clipboard-write"],
                )
                page = context.new_page()
                page.on("pageerror", lambda error: errors.append(str(error)))
                page.on(
                    "console",
                    lambda message: errors.append(message.text)
                    if message.type == "error"
                    else None,
                )
                page.goto(f"{URL}#/overview", wait_until="networkidle")
                metrics = page.evaluate(
                    """() => {
                      const visible = nodes => [...nodes].filter(node => {
                        const rect = node.getBoundingClientRect();
                        const style = getComputedStyle(node);
                        return rect.width > 1 && rect.height > 1 && style.visibility !== 'hidden';
                      });
                      const interactive = visible(document.querySelectorAll(
                        '.nav-link,.btn,.workspace-card,.artifact-link,.brand'
                      ));
                      return {
                        scrollWidth: document.documentElement.scrollWidth,
                        clientWidth: document.documentElement.clientWidth,
                        h1Count: document.querySelectorAll('h1').length,
                        navLinks: document.querySelectorAll('.nav-link').length,
                        views: document.querySelectorAll('.view').length,
                        visibleViews: visible(document.querySelectorAll('.view')).length,
                        monthMetric: document.querySelector('.metric strong')?.textContent.trim(),
                        minTouchHeight: Math.min(...interactive.map(node => node.getBoundingClientRect().height)),
                        menuVisible: visible(document.querySelectorAll('#mobileMenu')).length === 1,
                        railInert: document.querySelector('#workspaceRail').inert,
                        legacyHref: document.querySelector('.legacy')?.getAttribute('href'),
                      };
                    }"""
                )
                if metrics["scrollWidth"] > metrics["clientWidth"] + 1:
                    raise AssertionError(f"{name}: horizontal overflow")
                if metrics["h1Count"] != 1 or metrics["navLinks"] != 7 or metrics["views"] != 7:
                    raise AssertionError(f"{name}: shell structure incomplete")
                if metrics["visibleViews"] != 1 or metrics["minTouchHeight"] < 43.5:
                    raise AssertionError(
                        f"{name}: route visibility/touch target failed {metrics}"
                    )
                if metrics["legacyHref"] != "legacy-v1.html":
                    raise AssertionError(f"{name}: legacy report link missing")

                if name == "desktop":
                    visited = []
                    for route in ROUTES:
                        page.locator(f'.nav-link[data-route="{route}"]').click()
                        page.wait_for_timeout(30)
                        visited.append(
                            page.evaluate(
                                """route => ({
                                  hash: location.hash,
                                  title: document.querySelector('#workspaceTitle').textContent.trim(),
                                  current: document.querySelector('.nav-link[aria-current="page"]')?.dataset.route,
                                  inspector: document.querySelector('#inspectorRoute').textContent.trim(),
                                  visible: [...document.querySelectorAll('.view')]
                                    .filter(node => !node.hidden).map(node => node.id),
                                })""",
                                route,
                            )
                        )
                    for route, item in zip(ROUTES, visited):
                        if (
                            item["hash"] != f"#/{route}"
                            or item["current"] != route
                            or item["inspector"] != f"#/{route}"
                            or item["visible"] != [f"view-{route}"]
                        ):
                            raise AssertionError(f"route interaction failed: {route} {item}")
                    page.emulate_media(reduced_motion="reduce")
                    if not page.evaluate(
                        "matchMedia('(prefers-reduced-motion: reduce)').matches"
                    ):
                        raise AssertionError("reduced motion emulation failed")

                if name in {"mobile-large", "mobile-small"}:
                    if not metrics["menuVisible"] or not metrics["railInert"]:
                        raise AssertionError(f"{name}: initial mobile navigation state invalid")
                    page.locator("#mobileMenu").click()
                    opened = page.evaluate(
                        """() => ({
                          open: document.body.classList.contains('nav-open'),
                          expanded: document.querySelector('#mobileMenu').getAttribute('aria-expanded'),
                          inert: document.querySelector('#workspaceRail').inert,
                        })"""
                    )
                    page.locator('.nav-link[data-route="documents"]').click()
                    page.wait_for_timeout(50)
                    closed = page.evaluate(
                        """() => ({
                          hash: location.hash,
                          open: document.body.classList.contains('nav-open'),
                          expanded: document.querySelector('#mobileMenu').getAttribute('aria-expanded'),
                          inert: document.querySelector('#workspaceRail').inert,
                          title: document.querySelector('#workspaceTitle').textContent.trim(),
                        })"""
                    )
                    if not opened["open"] or opened["expanded"] != "true" or opened["inert"]:
                        raise AssertionError(f"{name}: mobile menu did not open {opened}")
                    if (
                        closed["hash"] != "#/documents"
                        or closed["open"]
                        or closed["expanded"] != "false"
                        or not closed["inert"]
                        or closed["title"] != "Documents"
                    ):
                        raise AssertionError(f"{name}: mobile route did not close menu {closed}")

                if name == "desktop":
                    verify_document_library(page, manifest, extraction)
                    verify_evidence_browser(page, bundle)
                    verify_quality_matrix(page, bundle)
                    verify_review_workspace(page, bundle)

                page.goto(f"{URL}#/documents", wait_until="networkidle")
                direct_title = page.locator("#workspaceTitle").inner_text()
                visible_direct = page.locator(".view:not([hidden])").get_attribute("id")
                if direct_title != "Documents" or visible_direct != "view-documents":
                    raise AssertionError(f"{name}: direct deep link failed")
                doc_metrics = page.evaluate(
                    """() => {
                      const visible = nodes => [...nodes].filter(node => {
                        const rect = node.getBoundingClientRect();
                        const style = getComputedStyle(node);
                        return rect.width > 1 && rect.height > 1 && style.visibility !== 'hidden';
                      });
                      const rows = [...document.querySelectorAll('#documentTableBody tr')];
                      const controls = visible(document.querySelectorAll(
                        '#view-documents button,#view-documents input,#view-documents select,' +
                        '#contextInspector a,#contextInspector button'
                      ));
                      return {
                        rowCount: rows.length,
                        tableHidden: document.querySelector('#docTableWrap').hidden,
                        emptyHidden: document.querySelector('#documentEmpty').hidden,
                        rowDisplay: rows.length ? getComputedStyle(rows[0]).display : null,
                        sortBarVisible: getComputedStyle(document.querySelector('#docSortBar')).display !== 'none',
                        minTouchHeight: Math.min(...controls.map(node => node.getBoundingClientRect().height)),
                        scrollWidth: document.documentElement.scrollWidth,
                        clientWidth: document.documentElement.clientWidth,
                      };
                    }"""
                )
                if (
                    doc_metrics["rowCount"] != 16
                    or doc_metrics["tableHidden"]
                    or not doc_metrics["emptyHidden"]
                    or doc_metrics["minTouchHeight"] < 43.5
                ):
                    raise AssertionError(f"{name}: document library metrics failed {doc_metrics}")
                if doc_metrics["scrollWidth"] > doc_metrics["clientWidth"] + 1:
                    raise AssertionError(f"{name}: document library horizontal overflow")
                expected_display = "table-row" if width > 1180 else "block"
                if doc_metrics["rowDisplay"] != expected_display:
                    raise AssertionError(
                        f"{name}: responsive table mode {doc_metrics['rowDisplay']} != {expected_display}"
                    )
                if doc_metrics["sortBarVisible"] != (width <= 1180):
                    raise AssertionError(f"{name}: responsive sort control visibility failed")

                if width <= 1180:
                    page.select_option("#docSort", "block_count")
                    page.wait_for_timeout(20)
                    sort_state = current_hash_state(page)
                    if sort_state.get("sort") != "block_count" or sort_state.get("dir") != "desc":
                        raise AssertionError(f"{name}: mobile sort selection failed {sort_state}")
                    block_values = page.evaluate(
                        """() => [...document.querySelectorAll('#documentTableBody .block-number')]
                          .map(node => Number(node.textContent.trim()))"""
                    )
                    if block_values != sorted(block_values, reverse=True):
                        raise AssertionError(f"{name}: mobile block descending sort failed")
                    page.click("#docSortDirection")
                    page.wait_for_timeout(20)
                    if current_hash_state(page).get("dir") != "asc":
                        raise AssertionError(f"{name}: mobile sort direction toggle failed")
                    if "low to high" not in page.locator("#docSortDirection").inner_text():
                        raise AssertionError(f"{name}: mobile sort direction label failed")
                    toggled_blocks = page.evaluate(
                        """() => [...document.querySelectorAll('#documentTableBody .block-number')]
                          .map(node => Number(node.textContent.trim()))"""
                    )
                    if toggled_blocks != sorted(toggled_blocks):
                        raise AssertionError(f"{name}: mobile block ascending sort failed")
                    page.goto(f"{URL}#/documents", wait_until="networkidle")
                    page.wait_for_function(
                        "document.querySelectorAll('#documentTableBody tr').length === 16"
                    )

                page.locator("#documentTableBody button").first.click()
                page.wait_for_timeout(25)
                selected_metrics = page.evaluate(
                    """() => {
                      const visible = nodes => [...nodes].filter(node => {
                        const rect = node.getBoundingClientRect();
                        const style = getComputedStyle(node);
                        return rect.width > 1 && rect.height > 1 && style.visibility !== 'hidden';
                      });
                      const source = document.querySelector('#sourceInspector');
                      const sourceControls = visible(document.querySelectorAll(
                        '#sourceInspector a,#sourceInspector button'
                      ));
                      return {
                        selectedRows: document.querySelectorAll('#documentTableBody tr.selected').length,
                        sourceVisible: !source.hidden && source.getBoundingClientRect().height > 1,
                        contextHidden: document.querySelector('#contextSections').hidden,
                        sourceLinks: sourceControls.length,
                        sourceMinTouchHeight: sourceControls.length
                          ? Math.min(...sourceControls.map(node => node.getBoundingClientRect().height))
                          : 0,
                        scrollWidth: document.documentElement.scrollWidth,
                        clientWidth: document.documentElement.clientWidth,
                      };
                    }"""
                )
                if (
                    selected_metrics["selectedRows"] != 1
                    or not selected_metrics["sourceVisible"]
                    or not selected_metrics["contextHidden"]
                    or selected_metrics["sourceLinks"] < 1
                    or selected_metrics["sourceMinTouchHeight"] < 43.5
                ):
                    raise AssertionError(
                        f"{name}: selected source inspector failed {selected_metrics}"
                    )
                if selected_metrics["scrollWidth"] > selected_metrics["clientWidth"] + 1:
                    raise AssertionError(f"{name}: selected library horizontal overflow")
                document_screenshot = OUTPUT / f"{name}-documents.png"
                page.screenshot(path=str(document_screenshot), full_page=False)
                with Image.open(document_screenshot) as image:
                    document_non_blank = any(
                        low != high for low, high in image.convert("RGB").getextrema()
                    )
                    document_screenshot_size = list(image.size)
                    if (
                        document_screenshot_size != [width, height]
                        or not document_non_blank
                    ):
                        raise AssertionError(f"{name}: invalid document screenshot")

                page.goto(f"{URL}#/evidence", wait_until="networkidle")
                page.wait_for_function(
                    "document.querySelectorAll('#evidenceList .evidence-item').length === 77"
                )
                evidence_metrics = page.evaluate(
                    """() => {
                      const visible = nodes => [...nodes].filter(node => {
                        const rect = node.getBoundingClientRect();
                        const style = getComputedStyle(node);
                        return rect.width > 1 && rect.height > 1 && style.visibility !== 'hidden';
                      });
                      const rows = document.querySelectorAll('#evidenceList .evidence-item');
                      const controls = visible(document.querySelectorAll(
                        '#view-evidence button,#view-evidence input,#view-evidence select,' +
                        '#contextInspector a,#contextInspector button'
                      ));
                      return {
                        rowCount: rows.length,
                        listHidden: document.querySelector('#evidenceList').hidden,
                        emptyHidden: document.querySelector('#evidenceEmpty').hidden,
                        minTouchHeight: Math.min(...controls.map(node => node.getBoundingClientRect().height)),
                        scrollWidth: document.documentElement.scrollWidth,
                        clientWidth: document.documentElement.clientWidth,
                      };
                    }"""
                )
                if (
                    evidence_metrics["rowCount"] != 77
                    or evidence_metrics["listHidden"]
                    or not evidence_metrics["emptyHidden"]
                    or evidence_metrics["minTouchHeight"] < 43.5
                ):
                    raise AssertionError(f"{name}: evidence browser metrics failed {evidence_metrics}")
                if evidence_metrics["scrollWidth"] > evidence_metrics["clientWidth"] + 1:
                    raise AssertionError(f"{name}: evidence browser horizontal overflow")

                page.locator("#evidenceList .evidence-select").first.click()
                page.wait_for_timeout(25)
                evidence_selected = page.evaluate(
                    """() => {
                      const visible = nodes => [...nodes].filter(node => {
                        const rect = node.getBoundingClientRect();
                        const style = getComputedStyle(node);
                        return rect.width > 1 && rect.height > 1 && style.visibility !== 'hidden';
                      });
                      const inspector = document.querySelector('#evidenceInspector');
                      const controls = visible(document.querySelectorAll(
                        '#evidenceInspector a,#evidenceInspector button'
                      ));
                      return {
                        selectedRows: document.querySelectorAll('#evidenceList .evidence-item.selected').length,
                        inspectorVisible: !inspector.hidden && inspector.getBoundingClientRect().height > 1,
                        sourceHidden: document.querySelector('#sourceInspector').hidden,
                        contextHidden: document.querySelector('#contextSections').hidden,
                        inspectorControls: controls.length,
                        minTouchHeight: controls.length
                          ? Math.min(...controls.map(node => node.getBoundingClientRect().height))
                          : 0,
                        scrollWidth: document.documentElement.scrollWidth,
                        clientWidth: document.documentElement.clientWidth,
                      };
                    }"""
                )
                if (
                    evidence_selected["selectedRows"] != 1
                    or not evidence_selected["inspectorVisible"]
                    or not evidence_selected["sourceHidden"]
                    or not evidence_selected["contextHidden"]
                    or evidence_selected["inspectorControls"] < 3
                    or evidence_selected["minTouchHeight"] < 43.5
                ):
                    raise AssertionError(
                        f"{name}: selected evidence inspector failed {evidence_selected}"
                    )
                if evidence_selected["scrollWidth"] > evidence_selected["clientWidth"] + 1:
                    raise AssertionError(f"{name}: selected evidence horizontal overflow")

                evidence_screenshot = OUTPUT / f"{name}-evidence.png"
                page.screenshot(path=str(evidence_screenshot), full_page=False)
                with Image.open(evidence_screenshot) as image:
                    evidence_non_blank = any(
                        low != high for low, high in image.convert("RGB").getextrema()
                    )
                    evidence_screenshot_size = list(image.size)
                    if (
                        evidence_screenshot_size != [width, height]
                        or not evidence_non_blank
                    ):
                        raise AssertionError(f"{name}: invalid evidence screenshot")

                page.goto(f"{URL}#/evidence?mode=matrix", wait_until="networkidle")
                page.wait_for_function(
                    "document.querySelectorAll('#matrixBody .matrix-cell-btn').length === 80"
                )
                matrix_metrics = page.evaluate(
                    """() => {
                      const visible = nodes => [...nodes].filter(node => {
                        const rect = node.getBoundingClientRect();
                        const style = getComputedStyle(node);
                        return rect.width > 1 && rect.height > 1 && style.visibility !== 'hidden';
                      });
                      const rows = [...document.querySelectorAll('#matrixBody tr[data-matrix-document]')];
                      const cells = [...document.querySelectorAll('#matrixBody .matrix-cell-btn')];
                      const controls = visible(document.querySelectorAll(
                        '#quality-matrix-pane button,#quality-matrix-pane input,' +
                        '#quality-matrix-pane select,#quality-matrix-pane a,' +
                        '#contextInspector a,#contextInspector button'
                      ));
                      return {
                        rowCount: rows.length,
                        cellCount: cells.length,
                        browserPaneHidden: document.querySelector('#evidence-browser-pane').hidden,
                        matrixPaneVisible: !document.querySelector('#quality-matrix-pane').hidden,
                        tableHidden: document.querySelector('#matrixTableWrap').hidden,
                        emptyHidden: document.querySelector('#matrixEmpty').hidden,
                        rowDisplay: rows.length ? getComputedStyle(rows[0]).display : null,
                        minTouchHeight: Math.min(...controls.map(node => node.getBoundingClientRect().height)),
                        scrollWidth: document.documentElement.scrollWidth,
                        clientWidth: document.documentElement.clientWidth,
                      };
                    }"""
                )
                if (
                    matrix_metrics["rowCount"] != 16
                    or matrix_metrics["cellCount"] != 80
                    or not matrix_metrics["browserPaneHidden"]
                    or not matrix_metrics["matrixPaneVisible"]
                    or matrix_metrics["tableHidden"]
                    or not matrix_metrics["emptyHidden"]
                    or matrix_metrics["minTouchHeight"] < 43.5
                ):
                    raise AssertionError(f"{name}: matrix metrics failed {matrix_metrics}")
                if matrix_metrics["scrollWidth"] > matrix_metrics["clientWidth"] + 1:
                    raise AssertionError(f"{name}: matrix horizontal overflow")
                matrix_expected_display = "table-row" if width > 1180 else "grid"
                if matrix_metrics["rowDisplay"] != matrix_expected_display:
                    raise AssertionError(
                        f"{name}: matrix layout {matrix_metrics['rowDisplay']} != {matrix_expected_display}"
                    )
                if "Comparison, not model accuracy." not in page.locator(
                    "#quality-matrix-pane .evidence-note-band"
                ).inner_text():
                    raise AssertionError(f"{name}: matrix warning is not visible")

                page.locator("#matrixBody .matrix-cell-btn").first.click()
                page.wait_for_timeout(25)
                matrix_selected = page.evaluate(
                    """() => {
                      const visible = nodes => [...nodes].filter(node => {
                        const rect = node.getBoundingClientRect();
                        const style = getComputedStyle(node);
                        return rect.width > 1 && rect.height > 1 && style.visibility !== 'hidden';
                      });
                      const inspector = document.querySelector('#qualityInspector');
                      const controls = visible(document.querySelectorAll(
                        '#qualityInspector a,#qualityInspector button'
                      ));
                      return {
                        selectedCells: document.querySelectorAll('#matrixBody .matrix-cell-btn[aria-pressed="true"]').length,
                        inspectorVisible: !inspector.hidden && inspector.getBoundingClientRect().height > 1,
                        evidenceHidden: document.querySelector('#evidenceInspector').hidden,
                        sourceHidden: document.querySelector('#sourceInspector').hidden,
                        contextHidden: document.querySelector('#contextSections').hidden,
                        inspectorControls: controls.length,
                        minTouchHeight: controls.length
                          ? Math.min(...controls.map(node => node.getBoundingClientRect().height))
                          : 0,
                        scrollWidth: document.documentElement.scrollWidth,
                        clientWidth: document.documentElement.clientWidth,
                      };
                    }"""
                )
                if (
                    matrix_selected["selectedCells"] != 1
                    or not matrix_selected["inspectorVisible"]
                    or not matrix_selected["evidenceHidden"]
                    or not matrix_selected["sourceHidden"]
                    or not matrix_selected["contextHidden"]
                    or matrix_selected["inspectorControls"] < 1
                    or matrix_selected["minTouchHeight"] < 43.5
                ):
                    raise AssertionError(
                        f"{name}: selected matrix inspector failed {matrix_selected}"
                    )
                if matrix_selected["scrollWidth"] > matrix_selected["clientWidth"] + 1:
                    raise AssertionError(f"{name}: selected matrix horizontal overflow")

                matrix_screenshot = OUTPUT / f"{name}-matrix.png"
                page.screenshot(path=str(matrix_screenshot), full_page=False)
                with Image.open(matrix_screenshot) as image:
                    matrix_non_blank = any(
                        low != high for low, high in image.convert("RGB").getextrema()
                    )
                    matrix_screenshot_size = list(image.size)
                    if (
                        matrix_screenshot_size != [width, height]
                        or not matrix_non_blank
                    ):
                        raise AssertionError(f"{name}: invalid matrix screenshot")

                page.evaluate(
                    """fixture => localStorage.setItem(
                      'documentSignalLab.manualReview.v1',
                      JSON.stringify(fixture)
                    )""",
                    review_fixture_store,
                )
                page.goto(
                    f"{URL}?qa_fixture={name}{review_fixture_hash}",
                    wait_until="networkidle",
                )
                page.wait_for_function(
                    "document.querySelector('#reviewDraftBadge').textContent.includes('Human reviewed')"
                )
                review_metrics = page.evaluate(
                    """() => {
                      const visible = nodes => [...nodes].filter(node => {
                        const rect = node.getBoundingClientRect();
                        const style = getComputedStyle(node);
                        return rect.width > 1 && rect.height > 1 && style.visibility !== 'hidden';
                      });
                      const controls = visible(document.querySelectorAll(
                        '#review-draft-pane button,#review-draft-pane select,' +
                        '#review-draft-pane textarea,#review-draft-pane input[type="text"],' +
                        '#review-draft-pane label.review-checkline,' +
                        '#review-evidence-list label.review-evidence-option,' +
                        '#reviewInspector a,#reviewInspector button'
                      ));
                      const gridColumns = getComputedStyle(
                        document.querySelector('.review-grid')
                      ).gridTemplateColumns.split(' ').filter(Boolean).length;
                      return {
                        paneVisible: !document.querySelector('#review-draft-pane').hidden,
                        browserHidden: document.querySelector('#evidence-browser-pane').hidden,
                        matrixHidden: document.querySelector('#quality-matrix-pane').hidden,
                        inspectorVisible: !document.querySelector('#reviewInspector').hidden,
                        inspectorTitle: document.querySelector('#inspectorTitle').textContent.trim(),
                        evidenceOptions: document.querySelectorAll('#reviewEvidenceList [data-review-evidence]').length,
                        selectedEvidence: document.querySelectorAll('#reviewEvidenceList [data-review-evidence]:checked').length,
                        reviewer: document.querySelector('#reviewReviewer').value,
                        label: document.querySelector('#reviewLabel').value,
                        confidence: document.querySelector('#reviewConfidence').value,
                        independent: document.querySelector('#reviewIndependentFlag').checked,
                        badge: document.querySelector('#reviewDraftBadge').textContent.trim(),
                        savedCount: document.querySelector('#reviewSavedCount').textContent.trim(),
                        humanCount: document.querySelector('#reviewHumanCount').textContent.trim(),
                        gridColumns,
                        minTouchHeight: Math.min(...controls.map(node => node.getBoundingClientRect().height)),
                        scrollWidth: document.documentElement.scrollWidth,
                        clientWidth: document.documentElement.clientWidth,
                      };
                    }"""
                )
                if (
                    not review_metrics["paneVisible"]
                    or not review_metrics["browserHidden"]
                    or not review_metrics["matrixHidden"]
                    or not review_metrics["inspectorVisible"]
                    or review_metrics["inspectorTitle"] != "Review context"
                    or review_metrics["evidenceOptions"] != 5
                    or review_metrics["selectedEvidence"] != 1
                    or review_metrics["reviewer"] != "presentation-reviewer"
                    or review_metrics["label"] != "risk_on"
                    or review_metrics["confidence"] != "medium"
                    or not review_metrics["independent"]
                    or review_metrics["badge"] != "Human reviewed · local"
                    or review_metrics["savedCount"] != "1"
                    or review_metrics["humanCount"] != "1"
                    or review_metrics["minTouchHeight"] < 43.5
                ):
                    raise AssertionError(f"{name}: review workspace metrics failed {review_metrics}")
                expected_review_columns = 1 if width <= 680 else 2
                if review_metrics["gridColumns"] != expected_review_columns:
                    raise AssertionError(
                        f"{name}: review grid columns {review_metrics['gridColumns']} != {expected_review_columns}"
                    )
                if review_metrics["scrollWidth"] > review_metrics["clientWidth"] + 1:
                    raise AssertionError(f"{name}: review workspace horizontal overflow")

                screenshot = OUTPUT / f"{name}.png"
                page.screenshot(path=str(screenshot), full_page=False)
                with Image.open(screenshot) as image:
                    non_blank = any(
                        low != high for low, high in image.convert("RGB").getextrema()
                    )
                    screenshot_size = list(image.size)
                    if screenshot_size != [width, height] or not non_blank:
                        raise AssertionError(f"{name}: invalid review screenshot")
                reports.append(
                    {
                        "viewport": name,
                        "width": width,
                        "height": height,
                        "scrollWidth": metrics["scrollWidth"],
                        "clientWidth": metrics["clientWidth"],
                        "navLinks": metrics["navLinks"],
                        "views": metrics["views"],
                        "visibleViews": metrics["visibleViews"],
                        "minTouchHeight": metrics["minTouchHeight"],
                        "documentRows": doc_metrics["rowCount"],
                        "documentLayout": doc_metrics["rowDisplay"],
                        "responsiveSortControl": doc_metrics["sortBarVisible"],
                        "documentMinTouchHeight": doc_metrics["minTouchHeight"],
                        "sourceMinTouchHeight": selected_metrics["sourceMinTouchHeight"],
                        "sourceInspectorVisible": selected_metrics["sourceVisible"],
                        "documentScreenshot": document_screenshot_size,
                        "documentScreenshotNonBlank": document_non_blank,
                        "evidenceRows": evidence_metrics["rowCount"],
                        "evidenceMinTouchHeight": evidence_metrics["minTouchHeight"],
                        "evidenceInspectorVisible": evidence_selected["inspectorVisible"],
                        "evidenceInspectorControls": evidence_selected["inspectorControls"],
                        "evidenceInspectorMinTouchHeight": evidence_selected["minTouchHeight"],
                        "evidenceScreenshot": evidence_screenshot_size,
                        "evidenceScreenshotNonBlank": evidence_non_blank,
                        "matrixRows": matrix_metrics["rowCount"],
                        "matrixCells": matrix_metrics["cellCount"],
                        "matrixLayout": matrix_metrics["rowDisplay"],
                        "matrixMinTouchHeight": matrix_metrics["minTouchHeight"],
                        "matrixInspectorVisible": matrix_selected["inspectorVisible"],
                        "matrixInspectorControls": matrix_selected["inspectorControls"],
                        "matrixInspectorMinTouchHeight": matrix_selected["minTouchHeight"],
                        "matrixScreenshot": matrix_screenshot_size,
                        "matrixScreenshotNonBlank": matrix_non_blank,
                        "reviewPaneVisible": review_metrics["paneVisible"],
                        "reviewEvidenceOptions": review_metrics["evidenceOptions"],
                        "reviewSelectedEvidence": review_metrics["selectedEvidence"],
                        "reviewGridColumns": review_metrics["gridColumns"],
                        "reviewMinTouchHeight": review_metrics["minTouchHeight"],
                        "reviewInspectorVisible": review_metrics["inspectorVisible"],
                        "reviewHumanCount": int(review_metrics["humanCount"]),
                        "screenshot": screenshot_size,
                        "nonBlank": non_blank,
                    }
                )
                page.close()
                context.close()
            browser.close()
    finally:
        server.terminate()
        try:
            server.wait(timeout=3)
        except subprocess.TimeoutExpired:
            server.kill()
    if errors:
        raise AssertionError(f"Browser errors: {errors}")
    payload = {
        "status": "pass",
        "manualReviewExportsValidated": True,
        "validatedExportVariants": [
            "human_reviewed",
            "draft_after_edit",
            "abstention_draft",
        ],
        "reports": reports,
    }
    (ROOT / "reports" / "v11_day05_manual_review_qa.json").write_text(
        json.dumps(payload, indent=2) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(payload, indent=2))


if __name__ == "__main__":
    main()
