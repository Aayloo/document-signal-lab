"""Desktop/mobile browser QA for the v1.1 product shell."""

from __future__ import annotations

import json
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "tmp" / "qa-v11-day02"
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


def main() -> None:
    manifest = json.loads(
        (ROOT / "data_sources" / "manifest.json").read_text(encoding="utf-8")
    )
    extraction = json.loads(
        (ROOT / "data_sources" / "text_extraction_manifest.json").read_text(
            encoding="utf-8"
        )
    )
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
                page = browser.new_page(viewport={"width": width, "height": height})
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
                screenshot = OUTPUT / f"{name}.png"
                page.screenshot(path=str(screenshot), full_page=False)
                with Image.open(screenshot) as image:
                    non_blank = any(
                        low != high for low, high in image.convert("RGB").getextrema()
                    )
                    screenshot_size = list(image.size)
                    if screenshot_size != [width, height] or not non_blank:
                        raise AssertionError(f"{name}: invalid screenshot")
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
                        "screenshot": screenshot_size,
                        "nonBlank": non_blank,
                    }
                )
                page.close()
            browser.close()
    finally:
        server.terminate()
        try:
            server.wait(timeout=3)
        except subprocess.TimeoutExpired:
            server.kill()
    if errors:
        raise AssertionError(f"Browser errors: {errors}")
    payload = {"status": "pass", "reports": reports}
    (ROOT / "reports" / "v11_day02_document_library_qa.json").write_text(
        json.dumps(payload, indent=2) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(payload, indent=2))


if __name__ == "__main__":
    main()
