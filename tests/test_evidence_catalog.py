from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator

from document_signal_lab.contracts import PROJECT_ROOT


def _load(relative: str) -> dict:
    return json.loads((PROJECT_ROOT / relative).read_text(encoding="utf-8"))


def _sha(relative: str) -> str:
    return hashlib.sha256((PROJECT_ROOT / relative).read_bytes()).hexdigest()


def test_evidence_catalog_schema_and_unlabelled_scope():
    schema = _load("schemas/evidence_catalog.schema.json")
    catalog = _load("data_sources/evidence_catalog.json")
    Draft202012Validator.check_schema(schema)
    Draft202012Validator(schema).validate(catalog)
    assert catalog["status"] == "candidate_excerpts_unlabelled"
    assert catalog["classification_status"] == "not_started_day4_scope"
    assert catalog["raw_text_committed"] is False
    assert all(item["label"] is None for item in catalog["excerpts"])
    assert all(item["direct_trade_instruction"] is False for item in catalog["excerpts"])


def test_catalog_is_concise_and_covers_all_documents_and_topics():
    catalog = _load("data_sources/evidence_catalog.json")
    assert len(catalog["documents"]) == 16
    assert catalog["summary"]["documents_with_candidates"] == 16
    assert catalog["summary"]["documents_without_candidates"] == []
    assert 1 <= len(catalog["excerpts"]) <= 80
    assert catalog["summary"]["maximum_quote_chars"] <= 360
    assert set(catalog["summary"]["topics"]) == {
        "market_stance",
        "inflation_focus",
        "rate_direction",
        "risk_appetite",
        "horizon",
    }
    assert all(count > 0 for count in catalog["summary"]["topics"].values())


def test_catalog_quotes_and_locators_are_unique():
    catalog = _load("data_sources/evidence_catalog.json")
    excerpts = catalog["excerpts"]
    assert len({item["excerpt_id"] for item in excerpts}) == len(excerpts)
    assert len({item["quote_sha256"] for item in excerpts}) == len(excerpts)
    assert len({(item["document_id"], item["locator"]) for item in excerpts}) == len(excerpts)
    for item in excerpts:
        assert hashlib.sha256(item["quote"].encode("utf-8")).hexdigest() == item["quote_sha256"]
        assert item["quote_chars"] == len(item["quote"])


def test_catalog_provenance_hashes_reconcile():
    catalog = _load("data_sources/evidence_catalog.json")
    extraction = _load("data_sources/text_extraction_manifest.json")
    assert catalog["source_manifest_sha256"] == _sha("data_sources/manifest.json")
    assert catalog["extraction_manifest_sha256"] == _sha(
        "data_sources/text_extraction_manifest.json"
    )
    assert catalog["keyword_config_sha256"] == _sha("configs/evidence_keywords_v1.json")
    assert extraction["field_extraction_status"] == "not_started_day3_scope"


def test_quotes_exactly_match_local_block_offsets_when_present():
    catalog = _load("data_sources/evidence_catalog.json")
    blocks_by_id: dict[str, dict] = {}
    missing_local_files = False
    for document in catalog["documents"]:
        path = PROJECT_ROOT / "data/processed/day3/2026-12-01" / (
            document["document_id"] + ".blocks.jsonl"
        )
        if not path.exists():
            missing_local_files = True
            break
        for line in path.read_text(encoding="utf-8").splitlines():
            row = json.loads(line)
            blocks_by_id[row["block_id"]] = row
    if missing_local_files:
        pytest.skip("Local block extracts are intentionally gitignored.")

    for excerpt in catalog["excerpts"]:
        block = blocks_by_id[excerpt["block_id"]]
        assert excerpt["locator"] == block["locator"]
        assert block["text"][
            excerpt["block_char_start"] : excerpt["block_char_end"]
        ] == excerpt["quote"]


def test_candidate_catalog_does_not_contain_model_or_backtest_code():
    source_files = {
        path.name for path in (PROJECT_ROOT / "src" / "document_signal_lab").glob("*.py")
    }
    assert "evidence.py" in source_files
    assert "classify.py" not in source_files
    assert "llm.py" not in source_files
    assert "overlay.py" not in source_files
    assert "backtest.py" not in source_files


def test_day4_log_records_constrained_scope():
    log = (PROJECT_ROOT / "logs" / "PROJECT_LOG.md").read_text(encoding="utf-8")
    assert "## Day 4 — 2026-12-02" in log
    assert "Day 5 唯一动作" in log
    assert "2026-12-03" in log
    assert "不分类" in log or "do not classify" in log.lower()

