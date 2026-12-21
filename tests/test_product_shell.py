from __future__ import annotations

import json
import re

from bs4 import BeautifulSoup

from document_signal_lab.contracts import PROJECT_ROOT


def _load(relative: str) -> dict:
    return json.loads((PROJECT_ROOT / relative).read_text(encoding="utf-8"))


def test_product_shell_has_seven_real_routes_and_preserves_legacy_report():
    html = (PROJECT_ROOT / "site" / "index.html").read_text(encoding="utf-8")
    soup = BeautifulSoup(html, "html.parser")
    routes = [node["data-route"] for node in soup.select(".nav-link[data-route]")]
    views = [node["id"] for node in soup.select(".view")]
    assert routes == [
        "overview",
        "documents",
        "evidence",
        "signals",
        "overlay",
        "backtest",
        "audit",
    ]
    assert views == [f"view-{route}" for route in routes]
    assert len(soup.find_all("h1")) == 1
    assert soup.select_one('a.legacy')["href"] == "legacy-v1.html"
    assert (PROJECT_ROOT / "site" / "legacy-v1.html").is_file()


def test_product_shell_uses_original_offline_assets_and_accessible_shell():
    html = (PROJECT_ROOT / "site" / "index.html").read_text(encoding="utf-8")
    assert [node.get("src") for node in BeautifulSoup(html, "html.parser").select("script[src]")] == [
        "data.js"
    ]
    assert "https://cdn" not in html
    assert 'aria-label="主要工作区"' in html
    assert 'aria-controls="workspaceRail"' in html
    assert "prefers-reduced-motion" in html
    assert ":focus-visible" in html
    assert "跳转到主要内容" not in html  # skip link text is shorter
    assert "跳到主要内容" in html
    assert not re.search(r"[\U0001F300-\U0001FAFF]", html)


def test_product_shell_keeps_honest_scope_in_default_view():
    html = (PROJECT_ROOT / "site" / "index.html").read_text(encoding="utf-8")
    for phrase in (
        "24 / 80",
        "证据链可审计，但组合增量很弱",
        "Real LLM calls 0",
        "Independent human gold",
        "Live PnL",
        "纸面研究",
        "Next build",
    ):
        assert phrase in html


def test_product_shell_browser_qa_passes_all_viewports():
    report = _load("reports/v11_day01_product_shell_qa.json")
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
        assert item["navLinks"] == 7
        assert item["views"] == 7
        assert item["visibleViews"] == 1
        assert item["minTouchHeight"] >= 44
        assert item["nonBlank"] is True


def test_day1_github_reference_records_cost_and_license_boundary():
    review = (PROJECT_ROOT / "reports" / "v11_day01_github_reference.md").read_text(
        encoding="utf-8"
    )
    assert "actualbudget/actual" in review
    assert "openbq-org/OpenBB" in review
    assert "Paid services/APIs used: **none**" in review
    assert "Third-party code/assets copied: **none**" in review
    assert "AGPL" in review


def test_v11_day1_log_records_only_shell_scope():
    log = (PROJECT_ROOT / "logs" / "PROJECT_LOG.md").read_text(encoding="utf-8")
    assert "## v1.1 Day 1 — 2026-12-21" in log
    assert "1 / 15" in log
    assert "GitHub" in log
    assert "不调用" in log or "No paid" in log

