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


def test_browser_matrix_reconciles_all_80_comparisons_and_24_agreements():
    evaluation = _load("data_sources/baseline_evaluation_full_v1.json")
    bundle = _page_data()["quality"]
    rows = bundle["matrix"]["rows"]
    fields = bundle["matrix"]["fields"]
    comparisons = bundle["comparisons"]
    reconciliation = bundle["matrix"]["reconciliation"]

    assert fields == [
        "market_stance",
        "inflation_focus",
        "rate_direction",
        "risk_appetite",
        "horizon",
    ]
    assert len(rows) == 16
    assert all(len(row["cells"]) == 5 for row in rows)
    assert len(comparisons) == 80
    assert len({item["comparison_id"] for item in comparisons}) == 80
    assert reconciliation == {
        "documents": 16,
        "fields": 5,
        "comparisons": 80,
        "agreements": 24,
        "expectedAgreements": 24,
        "delta": 0,
    }

    evaluation_by_key = {
        (item["document_id"], item["field"]): item
        for item in evaluation["comparisons"]
    }
    bundle_by_key = {
        (item["document_id"], item["field"]): item for item in comparisons
    }
    assert set(bundle_by_key) == set(evaluation_by_key)
    comparison_fields = (
        "baseline_label",
        "reference_label",
        "baseline_confidence",
        "reference_confidence",
        "label_matches",
        "error_category",
        "baseline_rationale_code",
        "reference_rationale",
    )
    for key, expected in evaluation_by_key.items():
        actual = bundle_by_key[key]
        for field in comparison_fields:
            assert actual[field] == expected[field], (key, field)
        assert len(actual["baseline_evidence"]) == len(expected["baseline_evidence"])
        assert len(actual["reference_evidence"]) == len(expected["reference_evidence"])
        assert actual["comparison_id"] == f"{key[0]}|{key[1]}"

    assert sum(item["label_matches"] for item in comparisons) == 24
    error_counts = {}
    for item in comparisons:
        error_counts[item["error_category"]] = error_counts.get(item["error_category"], 0) + 1
    assert error_counts == {
        "agreement": 24,
        "conflicting_specific_labels": 5,
        "baseline_abstention_missed_reference_label": 45,
        "abstention_state_mismatch": 6,
    }
    assert sum(row["agreement_count"] for row in rows) == 24
    for row in rows:
        assert row["comparison_count"] == 5
        assert row["agreement_count"] == sum(
            cell["label_matches"] for cell in row["cells"]
        )
    for field, stats in evaluation["fields"].items():
        matrix_agreements = sum(
            item["label_matches"] for item in comparisons if item["field"] == field
        )
        assert matrix_agreements == stats["agreement_count"]


def test_matrix_evidence_joins_baseline_and_exact_reference_quotes_without_inventing_links():
    catalog = _load("data_sources/evidence_catalog.json")
    extraction = _load("data_sources/text_extraction_manifest.json")
    bundle = _page_data()
    comparisons = bundle["quality"]["comparisons"]
    evidence_rows = bundle["evidence"]["rows"]
    evidence_by_id = {item["excerpt_id"]: item for item in evidence_rows}
    catalog_ids = {item["excerpt_id"] for item in catalog["excerpts"]}
    assert set(evidence_by_id) == catalog_ids

    baseline_count = 0
    reference_count = 0
    joined_reference_count = 0
    for comparison in comparisons:
        for item in comparison["baseline_evidence"]:
            baseline_count += 1
            assert item["excerpt_id"] in catalog_ids
            evidence = evidence_by_id[item["excerpt_id"]]
            assert item["quote"] == evidence["quote"]
            assert item["block_id"] == evidence["block_id"]
            assert item["locator"] == evidence["locator"]
            assert item["document_id"] == comparison["document_id"]
        for item in comparison["reference_evidence"]:
            reference_count += 1
            assert item["document_id"] == comparison["document_id"]
            if item["excerpt_id"]:
                joined_reference_count += 1
                evidence = evidence_by_id[item["excerpt_id"]]
                assert item["quote"] == evidence["quote"]
                assert item["locator"] == evidence["locator"]
                assert item["block_id"] == evidence["block_id"]
            else:
                assert item["block_id"] is None
                assert item["locator"]

    assert baseline_count == 100
    assert reference_count == 88
    assert joined_reference_count == 31
    assert len(extraction["documents"]) == 16
    assert any(
        item["reference_evidence"]
        and any(evidence["excerpt_id"] is None for evidence in item["reference_evidence"])
        for item in comparisons
    )
    assert any(
        item["reference_evidence"]
        and any(evidence["excerpt_id"] for evidence in item["reference_evidence"])
        for item in comparisons
    )


def test_quality_matrix_workspace_has_text_icon_states_filters_and_inspector():
    html = (PROJECT_ROOT / "site" / "index.html").read_text(encoding="utf-8")
    soup = BeautifulSoup(html, "html.parser")
    view = soup.select_one("#view-evidence")
    assert view is not None
    tabs = view.select(".mode-tab[data-evidence-mode]")
    assert [(tab["data-evidence-mode"], tab["href"]) for tab in tabs] == [
        ("excerpts", "#/evidence"),
        ("matrix", "#/evidence?mode=matrix"),
        ("review", "#/evidence?mode=review"),
    ]
    assert soup.select_one("#evidence-browser-pane") is not None
    pane = soup.select_one("#quality-matrix-pane[hidden]")
    assert pane is not None
    assert "Comparison, not model accuracy." in str(pane)
    assert "不是独立人工 gold" in str(pane)
    for control in ("matrixOutcome", "matrixError", "matrixConfidence"):
        assert pane.select_one(f"select#{control}") is not None
        assert soup.select_one(f"label[for='{control}']") is not None
    assert pane.select_one(
        "#qualityResultStatus[role='status'][aria-live='polite'][aria-atomic='true']"
    )
    assert pane.select_one("#matrixFieldStrip") is not None
    assert pane.select_one("#matrixHeadRow") is not None
    assert pane.select_one("#matrixBody") is not None
    assert pane.select_one("#matrixEmpty[hidden]") is not None
    assert pane.select_one("#matrixEmptyClear") is not None
    assert len(pane.select(".matrix-key-item")) == 4
    assert len(pane.select(".matrix-key-item svg")) == 4
    pane_text = " ".join(pane.stripped_strings)
    for state_label in (
        "Agreement",
        "Conflict",
        "Baseline abstained",
        "Abstention state mismatch",
    ):
        assert state_label in pane_text
    assert soup.select_one("#qualityInspector[hidden]") is not None


def test_quality_matrix_interactions_cover_url_filters_keyboard_and_two_sides():
    html = (PROJECT_ROOT / "site" / "index.html").read_text(encoding="utf-8")
    for contract in (
        "readMatrixState",
        "writeMatrixState",
        "matrixComparisonMatches",
        "buildMatrixHash",
        "data-comparison-id",
        "aria-pressed",
        "ArrowLeft",
        "ArrowRight",
        "ArrowUp",
        "ArrowDown",
        "Quality comparison",
        "Deterministic baseline",
        "Provisional reference · non-human",
        "baseline_evidence",
        "reference_evidence",
    ):
        assert contract in html


def test_day4_browser_qa_covers_six_viewports_matrix_states_and_targets():
    report = _load("reports/v11_day04_signal_quality_matrix_qa.json")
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
        assert item["matrixRows"] == 16
        assert item["matrixCells"] == 80
        assert item["matrixLayout"] == (
            "table-row" if item["width"] > 1180 else "grid"
        )
        assert item["matrixMinTouchHeight"] >= 44
        assert item["matrixInspectorVisible"] is True
        assert item["matrixInspectorControls"] >= 1
        assert item["matrixInspectorMinTouchHeight"] >= 44
        assert item["evidenceRows"] == 77
        assert item["documentRows"] == 16
        assert item["documentScreenshot"] == [item["width"], item["height"]]
        assert item["evidenceScreenshot"] == [item["width"], item["height"]]
        assert item["screenshot"] == [item["width"], item["height"]]
        assert item["documentScreenshotNonBlank"] is True
        assert item["evidenceScreenshotNonBlank"] is True
        assert item["nonBlank"] is True


def test_day4_github_reference_records_comparison_boundary_and_zero_cost():
    review = (PROJECT_ROOT / "reports" / "v11_day04_github_reference.md").read_text(
        encoding="utf-8"
    )
    for repository in (
        "microsoft/qlib",
        "QuantConnect/Lean",
        "evidentlyai/evidently",
        "fivetran/great_expectations",
    ):
        assert repository in review
    assert "## Adopted patterns" in review
    assert "## Rejected patterns" in review
    assert "color is supplementary" in review.lower()
    assert "Paid services/APIs used: **none**" in review
    assert "Third-party code/assets copied: **none**" in review
    plan = (PROJECT_ROOT / "docs" / "PRODUCT_V2_15D_PLAN.md").read_text(
        encoding="utf-8"
    )
    log = (PROJECT_ROOT / "logs" / "PROJECT_LOG.md").read_text(encoding="utf-8")
    assert "### Day 4 — Signal quality matrix" in plan
    assert "## v1.1 Day 4 — 2026-12-24" in log
    assert "v1.1 progress: **4 / 15**" in log
