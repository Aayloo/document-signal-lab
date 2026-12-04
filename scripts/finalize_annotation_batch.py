"""Assemble the reviewed decisions into evidence-backed annotation records."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from document_signal_lab.contracts import ANNOTATION_FIELDS


SENTENCE_RE = re.compile(r"[^.!?]+(?:[.!?]+(?=\s|$)|$)")


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def sentence_for_match(text: str, match_text: str, limit: int = 500) -> str:
    match = re.search(re.escape(match_text), text, flags=re.IGNORECASE)
    if not match:
        normalized_chars = []
        original_indexes = []
        for index, char in enumerate(text):
            if char.isalnum() or char in "%½¾":
                normalized_chars.append(char.lower())
                original_indexes.append(index)
        normalized_text = "".join(normalized_chars)
        normalized_match = "".join(
            char.lower() for char in match_text if char.isalnum() or char in "%½¾"
        )
        normalized_position = normalized_text.find(normalized_match)
        if normalized_position < 0:
            raise ValueError(f"Evidence phrase not found: {match_text!r}")
        original_start = original_indexes[normalized_position]
        original_end = original_indexes[normalized_position + len(normalized_match) - 1]
        match = re.match(r".*", text[original_start : original_end + 1], flags=re.DOTALL)
        match_start = original_start
    else:
        match_start = match.start()
    for sentence in SENTENCE_RE.finditer(text):
        if sentence.start() <= match_start < sentence.end():
            quote = sentence.group(0).strip()
            if len(quote) > limit:
                start = max(0, match_start - sentence.start() - 180)
                end = min(len(quote), start + limit)
                quote = quote[start:end].strip()
            return quote
    return text[max(0, match_start - 150) : match_start + 300].strip()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--decisions", default="annotations/batch_01/review_decisions_v1.json")
    parser.add_argument("--source-manifest", default="data_sources/manifest.json")
    parser.add_argument("--extraction-manifest", default="data_sources/text_extraction_manifest.json")
    parser.add_argument("--evidence-catalog", default="data_sources/evidence_catalog.json")
    parser.add_argument("--baseline", default="data_sources/deterministic_baseline_v1.json")
    parser.add_argument("--output", default="annotations/batch_01/batch.json")
    args = parser.parse_args()

    paths = {
        name: (PROJECT_ROOT / value).resolve()
        for name, value in {
            "decisions": args.decisions,
            "source_manifest": args.source_manifest,
            "extraction_manifest": args.extraction_manifest,
            "evidence_catalog": args.evidence_catalog,
            "baseline": args.baseline,
            "output": args.output,
        }.items()
    }
    decisions = json.loads(paths["decisions"].read_text(encoding="utf-8"))
    source_manifest = json.loads(paths["source_manifest"].read_text(encoding="utf-8"))
    extraction_manifest = json.loads(paths["extraction_manifest"].read_text(encoding="utf-8"))
    evidence_catalog = json.loads(paths["evidence_catalog"].read_text(encoding="utf-8"))

    sources = {item["document_id"]: item for item in source_manifest["documents"]}
    extraction = {item["document_id"]: item for item in extraction_manifest["documents"]}
    catalog = {item["excerpt_id"]: item for item in evidence_catalog["excerpts"]}
    reviewed_at = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")

    documents = []
    for reviewed in decisions["documents"]:
        document_id = reviewed["document_id"]
        source = sources[document_id]
        extraction_item = extraction[document_id]
        blocks = {
            row["block_id"]: row
            for row in (
                json.loads(line)
                for line in (PROJECT_ROOT / extraction_item["blocks_file"])
                .read_text(encoding="utf-8")
                .splitlines()
                if line.strip()
            )
        }

        if set(reviewed["fields"]) != set(ANNOTATION_FIELDS):
            raise ValueError(f"{document_id} does not cover exactly the five annotation fields.")

        fields = {}
        for field_name in ANNOTATION_FIELDS:
            decision = reviewed["fields"][field_name]
            evidence_records = []
            for evidence in decision["evidence"]:
                if "excerpt_id" in evidence:
                    source_excerpt = catalog[evidence["excerpt_id"]]
                    evidence_records.append(
                        {
                            "locator": source_excerpt["locator"],
                            "quote": source_excerpt["quote"],
                            "quote_is_exact": True,
                        }
                    )
                elif "block_id" in evidence:
                    block = blocks[evidence["block_id"]]
                    quote = sentence_for_match(block["text"], evidence["match_text"])
                    evidence_records.append(
                        {
                            "locator": block["locator"],
                            "quote": quote,
                            "quote_is_exact": True,
                        }
                    )
                elif "absence_locator" in evidence:
                    evidence_records.append(
                        {
                            "locator": evidence["absence_locator"],
                            "quote": None,
                            "quote_is_exact": False,
                        }
                    )
                else:
                    raise ValueError(f"{document_id}/{field_name} has an invalid evidence reference.")
            fields[field_name] = {
                "label": decision["label"],
                "confidence": decision["confidence"],
                "evidence": evidence_records,
                "rationale": decision["rationale"],
            }

        documents.append(
            {
                "document_id": document_id,
                "source": {
                    "publisher": source["publisher"],
                    "title": source["title"],
                    "source_url": source["direct_url"],
                    "publication_date": source["publication_date"],
                    "publication_timezone": source["publication_timezone"],
                    "available_at_utc": source["available_at_utc"],
                    "retrieved_at_utc": source["retrieved_at_utc"],
                    "sha256": source["sha256"],
                },
                "text_route": source["text_route"],
                "fields": fields,
                "human_reviewed": False,
                "reviewer_id": decisions["reviewer_id"],
                "reviewed_at_utc": reviewed_at,
                "direct_trade_instruction": False,
                "notes": reviewed["review_notes"],
            }
        )

    batch = {
        "schema_version": "annotation-batch-v1",
        "batch_id": decisions["batch_id"],
        "generated_at_utc": reviewed_at,
        "review_mode": decisions["review_mode"],
        "reviewer_id": decisions["reviewer_id"],
        "human_reviewed": False,
        "baseline_visible": decisions["baseline_visible"],
        "independent_of_baseline": decisions["independent_of_baseline"],
        "intended_use": decisions["intended_use"],
        "status": "provisional_review_pending_independent_human_review",
        "decisions_sha256": sha256_file(paths["decisions"]),
        "source_manifest_sha256": sha256_file(paths["source_manifest"]),
        "extraction_manifest_sha256": sha256_file(paths["extraction_manifest"]),
        "evidence_catalog_sha256": sha256_file(paths["evidence_catalog"]),
        "baseline_sha256": sha256_file(paths["baseline"]),
        "documents": documents,
    }
    paths["output"].parent.mkdir(parents=True, exist_ok=True)
    paths["output"].write_text(
        json.dumps(batch, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(f"Wrote {len(documents)} reviewed documents x 5 fields to {paths['output']}")


if __name__ == "__main__":
    main()

