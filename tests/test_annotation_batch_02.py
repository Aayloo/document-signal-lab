from __future__ import annotations

import hashlib
import json

import pytest
from jsonschema import Draft202012Validator

from document_signal_lab.contracts import ANNOTATION_FIELDS, PROJECT_ROOT


def _load(relative: str) -> dict:
    return json.loads((PROJECT_ROOT / relative).read_text(encoding="utf-8"))


def _sha(relative: str) -> str:
    return hashlib.sha256((PROJECT_ROOT / relative).read_bytes()).hexdigest()


def test_batch_02_metadata_schema_and_scope():
    batch_schema = _load("schemas/annotation_batch.schema.json")
    document_schema = _load("schemas/document_annotation.schema.json")
    manifest = _load("data_sources/manifest.json")
    batch = _load("annotations/batch_02/batch.json")
    Draft202012Validator(batch_schema).validate(batch)
    validator = Draft202012Validator(document_schema)
    assert batch["batch_id"] == "batch_02_remaining_8"
    assert len(batch["documents"]) == 8
    assert [item["document_id"] for item in batch["documents"]] == [
        item["document_id"] for item in manifest["documents"][8:]
    ]
    for document in batch["documents"]:
        validator.validate(document)
        assert set(document["fields"]) == set(ANNOTATION_FIELDS)


def test_batch_02_is_provisional_and_not_an_independent_human_reference():
    batch = _load("annotations/batch_02/batch.json")
    assert batch["review_mode"] == "agent_assisted_source_review"
    assert batch["human_reviewed"] is False
    assert batch["baseline_visible"] is True
    assert batch["independent_of_baseline"] is False
    assert batch["status"] == "provisional_review_pending_independent_human_review"
    assert all(document["human_reviewed"] is False for document in batch["documents"])
    assert all(
        document["direct_trade_instruction"] is False
        for document in batch["documents"]
    )


def test_batch_02_provenance_hashes_reconcile():
    batch = _load("annotations/batch_02/batch.json")
    assert batch["decisions_sha256"] == _sha(
        "annotations/batch_02/review_decisions_v1.json"
    )
    assert batch["source_manifest_sha256"] == _sha("data_sources/manifest.json")
    assert batch["extraction_manifest_sha256"] == _sha(
        "data_sources/text_extraction_manifest.json"
    )
    assert batch["evidence_catalog_sha256"] == _sha(
        "data_sources/evidence_catalog.json"
    )
    assert batch["baseline_sha256"] == _sha(
        "data_sources/deterministic_baseline_v1.json"
    )


def test_batch_02_evidence_matches_local_text_when_available():
    extraction = _load("data_sources/text_extraction_manifest.json")
    batch = _load("annotations/batch_02/batch.json")
    blocks = {}
    for item in extraction["documents"][8:]:
        path = PROJECT_ROOT / item["blocks_file"]
        if not path.exists():
            pytest.skip("Local extracted blocks are intentionally gitignored.")
        for line in path.read_text(encoding="utf-8").splitlines():
            block = json.loads(line)
            blocks[(item["document_id"], block["locator"])] = block

    for document in batch["documents"]:
        for field in ANNOTATION_FIELDS:
            for evidence in document["fields"][field]["evidence"]:
                if evidence["quote"] is None:
                    assert evidence["locator"].startswith("full-document screening")
                    continue
                source = blocks[(document["document_id"], evidence["locator"])]
                assert evidence["quote"] in source["text"]
                assert evidence["quote_is_exact"] is True


def test_batch_02_has_40_records_and_all_risk_appetite_is_absent():
    batch = _load("annotations/batch_02/batch.json")
    records = [
        value
        for document in batch["documents"]
        for value in document["fields"].values()
    ]
    assert len(records) == 40
    risk_appetite = [
        document["fields"]["risk_appetite"]
        for document in batch["documents"]
    ]
    assert all(item["label"] == "not_mentioned" for item in risk_appetite)


def test_day9_log_records_batch_02_scope():
    log = (PROJECT_ROOT / "logs" / "PROJECT_LOG.md").read_text(encoding="utf-8")
    assert "## Day 9 — 2026-12-09" in log
    assert "Day 10 唯一动作" in log
    assert "2026-12-10" in log
    assert "batch 02" in log.lower() or "第二批" in log
    assert "不调用真实模型" in log or "Do not call a real model" in log

