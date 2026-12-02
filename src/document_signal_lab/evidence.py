"""Deterministic selection of short, locator-backed evidence candidates."""

from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any


SENTENCE_RE = re.compile(r"[^.!?]+(?:[.!?]+(?=\s|$)|$)")


def sha256_text(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def _keyword_counts(text: str, keyword_groups: dict[str, list[str]]) -> dict[str, int]:
    lowered = text.lower()
    counts = {}
    for topic, keywords in keyword_groups.items():
        count = sum(lowered.count(keyword.lower()) for keyword in keywords)
        if count:
            counts[topic] = count
    return counts


def _trim_window(text: str, start: int, end: int, limit: int) -> tuple[int, int]:
    start = max(0, start)
    end = min(len(text), end)
    while start < end and text[start].isspace():
        start += 1
    while end > start and text[end - 1].isspace():
        end -= 1
    if end - start <= limit:
        return start, end

    cut = start + limit
    candidates = [text.rfind(" ", start, cut), text.rfind(";", start, cut), text.rfind(",", start, cut)]
    boundary = max(candidates)
    if boundary > start + limit // 2:
        cut = boundary
    return start, cut


def _best_excerpt(
    text: str,
    keyword_groups: dict[str, list[str]],
    max_chars: int,
) -> tuple[str, int, int, dict[str, int]] | None:
    sentences = []
    for match in SENTENCE_RE.finditer(text):
        sentence = match.group(0)
        counts = _keyword_counts(sentence, keyword_groups)
        if counts:
            score = sum(counts.values())
            sentences.append((score, match.start(), match.end(), counts))
    if not sentences:
        return None

    _, start, end, counts = max(sentences, key=lambda item: (item[0], -item[1]))
    start, end = _trim_window(text, start, end, max_chars)
    excerpt = text[start:end].strip()
    if not excerpt:
        return None
    if excerpt != text[start:end]:
        start = text.find(excerpt, start)
        end = start + len(excerpt)
    return excerpt, start, end, dict(sorted(counts.items(), key=lambda item: (-item[1], item[0])))


def select_document_excerpts(
    document: dict[str, Any],
    blocks_path: Path,
    config: dict[str, Any],
    blocked_quote_hashes: set[str] | None = None,
) -> list[dict[str, Any]]:
    blocked_quote_hashes = blocked_quote_hashes or set()
    rows = [
        json.loads(line)
        for line in blocks_path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    excluded_prefixes = tuple(prefix.lower() for prefix in config["excluded_prefixes"])
    candidates = []
    for row in rows:
        if row["block_type"] not in {"p", "li", "blockquote", "figcaption", "paragraph"}:
            continue
        if row["text_chars"] < config["minimum_excerpt_chars"]:
            continue
        if row["text"].lower().startswith(excluded_prefixes):
            continue
        excerpt = _best_excerpt(
            row["text"],
            config["topics"],
            int(config["max_excerpt_chars"]),
        )
        if excerpt is None:
            continue
        quote, start, end, counts = excerpt
        if len(quote) < config["minimum_excerpt_chars"]:
            continue
        if sha256_text(quote) in blocked_quote_hashes:
            continue
        score = sum(counts.values())
        candidates.append(
            {
                "block": row,
                "quote": quote,
                "block_char_start": start,
                "block_char_end": end,
                "topic_counts": counts,
                "score": score,
            }
        )

    selected = []
    covered_topics: set[str] = set()
    remaining = candidates
    while remaining and len(selected) < config["max_excerpts_per_document"]:
        ranked = sorted(
            remaining,
            key=lambda item: (
                item["score"] + 8 * len(set(item["topic_counts"]) - covered_topics),
                len(item["topic_counts"]),
                item["score"],
            ),
            reverse=True,
        )
        choice = ranked[0]
        remaining = [item for item in remaining if item is not choice]
        if any(item["quote"] == choice["quote"] for item in selected):
            continue
        selected.append(choice)
        covered_topics.update(choice["topic_counts"])
    return selected


def build_catalog(
    source_manifest: dict[str, Any],
    extraction_manifest: dict[str, Any],
    config: dict[str, Any],
    source_manifest_sha256: str,
    extraction_manifest_sha256: str,
    config_sha256: str,
) -> dict[str, Any]:
    source_by_id = {item["document_id"]: item for item in source_manifest["documents"]}
    excerpts = []
    document_summaries = []
    topic_counts: Counter[str] = Counter()
    seen_quote_hashes: set[str] = set()

    for extraction in extraction_manifest["documents"]:
        document = source_by_id[extraction["document_id"]]
        selected = select_document_excerpts(
            document,
            Path(extraction["blocks_file"]),
            config,
            seen_quote_hashes,
        )
        document_topics = Counter()
        for index, item in enumerate(selected, start=1):
            block = item["block"]
            excerpt_id = f"{document['document_id']}_E{index:02d}"
            topics = list(item["topic_counts"])
            quote_hash = sha256_text(item["quote"])
            seen_quote_hashes.add(quote_hash)
            document_topics.update(topics)
            topic_counts.update(topics)
            excerpts.append(
                {
                    "excerpt_id": excerpt_id,
                    "document_id": document["document_id"],
                    "publisher": document["publisher"],
                    "source_title": document["title"],
                    "source_url": document["direct_url"],
                    "publication_date": document["publication_date"],
                    "available_at_utc": document["available_at_utc"],
                    "block_id": block["block_id"],
                    "locator": block["locator"],
                    "section_path": block["section_path"],
                    "page": block["page"],
                    "block_char_start": item["block_char_start"],
                    "block_char_end": item["block_char_end"],
                    "quote": item["quote"],
                    "quote_chars": len(item["quote"]),
                    "quote_sha256": quote_hash,
                    "candidate_topics": topics,
                    "topic_keyword_counts": item["topic_counts"],
                    "selection_method": "deterministic_keyword_sentence_window",
                    "label": None,
                    "classification_status": "not_started_day4_scope",
                    "human_review_status": "candidate_unreviewed",
                    "direct_trade_instruction": False,
                }
            )
        document_summaries.append(
            {
                "document_id": document["document_id"],
                "candidate_excerpt_count": len(selected),
                "candidate_topics": sorted(document_topics),
                "candidate_topic_coverage": len(document_topics),
            }
        )

    return {
        "schema_version": "evidence-catalog-v1",
        "generated_for": "2026-12-02",
        "status": "candidate_excerpts_unlabelled",
        "source_manifest_sha256": source_manifest_sha256,
        "extraction_manifest_sha256": extraction_manifest_sha256,
        "keyword_config_sha256": config_sha256,
        "classification_status": "not_started_day4_scope",
        "raw_text_committed": False,
        "selection": {
            "method": "deterministic_keyword_sentence_window",
            "max_excerpt_chars": config["max_excerpt_chars"],
            "max_excerpts_per_document": config["max_excerpts_per_document"],
            "excluded_prefixes": config["excluded_prefixes"]
        },
        "summary": {
            "documents": len(document_summaries),
            "documents_with_candidates": sum(
                item["candidate_excerpt_count"] > 0 for item in document_summaries
            ),
            "excerpts": len(excerpts),
            "maximum_quote_chars": max((item["quote_chars"] for item in excerpts), default=0),
            "topics": dict(sorted(topic_counts.items())),
            "documents_without_candidates": [
                item["document_id"]
                for item in document_summaries
                if item["candidate_excerpt_count"] == 0
            ]
        },
        "documents": document_summaries,
        "excerpts": excerpts
    }

