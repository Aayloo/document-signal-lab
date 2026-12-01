"""Structure-preserving text extraction for frozen HTML and text PDFs."""

from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from dataclasses import dataclass
from io import BytesIO
from pathlib import Path
from typing import Any

from bs4 import BeautifulSoup, Tag
from pypdf import PdfReader


SPACE_RE = re.compile(r"\s+")
WORD_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9'’._%-]*")
HEADING_LEVEL = {"h1": 1, "h2": 2, "h3": 3, "h4": 4}


@dataclass
class TextBlock:
    block_id: str
    block_type: str
    locator: str
    section_path: str
    page: int | None
    text: str

    def as_record(self, char_start: int | None = None, char_end: int | None = None) -> dict[str, Any]:
        return {
            "block_id": self.block_id,
            "block_type": self.block_type,
            "locator": self.locator,
            "section_path": self.section_path,
            "page": self.page,
            "char_start": char_start,
            "char_end": char_end,
            "text_chars": len(self.text),
            "text": self.text,
        }


def clean_text(value: str) -> str:
    value = value.replace("\u00a0", " ")
    return SPACE_RE.sub(" ", value).strip()


def text_metrics(text: str) -> dict[str, Any]:
    return {
        "text_chars": len(text),
        "non_whitespace_chars": sum(not char.isspace() for char in text),
        "word_count": len(WORD_RE.findall(text)),
    }


def sha256_bytes(payload: bytes) -> str:
    return hashlib.sha256(payload).hexdigest()


def _section_path(stack: list[tuple[int, str]]) -> str:
    return " > ".join(text for _, text in stack) if stack else "Document root"


def _select_html_container(
    soup: BeautifulSoup,
    publisher: str,
    selectors: dict[str, list[str]],
) -> tuple[Tag, str]:
    candidates = selectors.get(publisher)
    if not candidates:
        raise ValueError(f"No HTML content selector configured for {publisher}.")

    for selector in candidates:
        matches = [
            (len(clean_text(node.get_text(" ", strip=True))), node)
            for node in soup.select(selector)
        ]
        if not matches:
            continue
        score, node = max(matches, key=lambda item: item[0])
        if score >= 100:
            return node, selector
    raise ValueError(f"No usable HTML content container for {publisher}.")


def _should_skip_node(node: Tag, container: Tag) -> bool:
    if node.name == "li" and node.find(["p", "li"]):
        return True
    if node.name == "tr" and node.find("tr"):
        return True
    if node.find_parent(["table"]) is not None and node.name != "tr":
        return True
    if node.find_parent(["nav", "footer", "header", "aside"]) is not None:
        return True
    return container is None


def extract_html(
    document_id: str,
    payload: bytes,
    publisher: str,
    config: dict[str, Any],
) -> tuple[str, list[TextBlock], dict[str, Any]]:
    soup = BeautifulSoup(payload, "html.parser")
    selectors = config["publisher_selectors"]
    container, selector = _select_html_container(soup, publisher, selectors)

    for target in container.select(", ".join(config["html"]["remove_selectors"])):
        target.decompose()

    blocks: list[TextBlock] = []
    section_stack: list[tuple[int, str]] = []
    block_index = 0
    heading_count = 0
    previous_text = ""
    for node in container.find_all(config["html"]["block_tags"]):
        if _should_skip_node(node, container):
            continue
        if node.name == "tr":
            cells = [clean_text(cell.get_text(" ", strip=True)) for cell in node.find_all(["th", "td"])]
            text = " | ".join(cell for cell in cells if cell)
        else:
            text = clean_text(node.get_text(" ", strip=True))
        if len(text) < 2:
            continue
        if text == previous_text:
            continue
        previous_text = text

        level = HEADING_LEVEL.get(node.name)
        if level is not None:
            heading_count += 1
            section_stack = [(depth, title) for depth, title in section_stack if depth < level]
            section_stack.append((level, text))
            section_path = _section_path(section_stack[:-1]) if len(section_stack) > 1 else "Document root"
        else:
            section_path = _section_path(section_stack)

        block_index += 1
        block_type = "heading" if level is not None else node.name
        locator = f"html:{selector} > {section_path} > block {block_index}"
        blocks.append(
            TextBlock(
                block_id=f"{document_id}_B{block_index:05d}",
                block_type=block_type,
                locator=locator,
                section_path=section_path,
                page=None,
                text=text,
            )
        )

    output_text = "\n\n".join(block.text for block in blocks)
    section_count = len({block.section_path for block in blocks if block.block_type != "heading"})
    return output_text, blocks, {
        "parser": "beautifulsoup4-html.parser",
        "content_selector": selector,
        "heading_count": heading_count,
        "section_count": section_count,
    }


def extract_pdf(
    document_id: str,
    payload: bytes,
    config: dict[str, Any],
) -> tuple[str, list[TextBlock], dict[str, Any]]:
    reader = PdfReader(BytesIO(payload))
    blocks: list[TextBlock] = []
    page_chars: list[int] = []
    block_index = 0

    for page_number, page in enumerate(reader.pages, start=1):
        text = (page.extract_text() or "").replace("\r\n", "\n").replace("\r", "\n")
        page_chars.append(len(text.strip()))
        paragraphs = [clean_text(part) for part in re.split(r"\n\s*\n+", text)]
        paragraphs = [part for part in paragraphs if len(part) >= 2]
        if not paragraphs and text.strip():
            paragraphs = [clean_text(text)]
        for paragraph_index, paragraph in enumerate(paragraphs, start=1):
            block_index += 1
            locator = f"pdf:page {page_number}, block {paragraph_index}"
            blocks.append(
                TextBlock(
                    block_id=f"{document_id}_B{block_index:05d}",
                    block_type="paragraph",
                    locator=locator,
                    section_path=f"Page {page_number}",
                    page=page_number,
                    text=paragraph,
                )
            )

    output_text = "\n\n".join(block.text for block in blocks)
    text_pages = sum(chars > 0 for chars in page_chars)
    low_text_pages = sum(0 < chars < 100 for chars in page_chars)
    return output_text, blocks, {
        "parser": "pypdf",
        "content_selector": None,
        "heading_count": 0,
        "section_count": text_pages,
        "page_count": len(page_chars),
        "text_page_count": text_pages,
        "empty_page_count": len(page_chars) - text_pages,
        "low_text_page_count": low_text_pages,
        "text_page_ratio": round(text_pages / max(1, len(page_chars)), 4),
        "minimum_page_chars": min(page_chars) if page_chars else 0,
        "maximum_page_chars": max(page_chars) if page_chars else 0,
    }


def extract_document(
    document: dict[str, Any],
    raw_path: Path,
    output_dir: Path,
    config: dict[str, Any],
) -> dict[str, Any]:
    payload = raw_path.read_bytes()
    if sha256_bytes(payload) != document["sha256"]:
        raise ValueError(f"{document['document_id']} source hash changed before extraction.")

    if document["format"] == "pdf":
        text, blocks, structure = extract_pdf(document["document_id"], payload, config)
        quality = config["pdf"]
    else:
        text, blocks, structure = extract_html(
            document["document_id"], payload, document["publisher"], config
        )
        quality = config["html"]

    text_path = output_dir / f"{document['document_id']}.txt"
    blocks_path = output_dir / f"{document['document_id']}.blocks.jsonl"
    text_path.parent.mkdir(parents=True, exist_ok=True)
    text_path.write_text(text + "\n", encoding="utf-8")

    line_records = []
    cursor = 0
    for block in blocks:
        record = block.as_record(cursor, cursor + len(block.text))
        line_records.append(record)
        cursor += len(block.text) + 2
    blocks_payload = "".join(json.dumps(record, ensure_ascii=False) + "\n" for record in line_records)
    blocks_path.write_text(blocks_payload, encoding="utf-8")

    duplicate_counter = Counter(block.text for block in blocks if len(block.text) >= 40)
    duplicate_chars = sum(
        (count - 1) * len(text_value)
        for text_value, count in duplicate_counter.items()
        if count > 1
    )
    duplicate_ratio = duplicate_chars / max(1, len(text))
    locator_coverage = (
        sum(bool(block.locator) for block in blocks) / len(blocks) if blocks else 0.0
    )

    metrics = text_metrics(text)
    warnings: list[str] = []
    if metrics["text_chars"] < quality["minimum_text_chars"]:
        warnings.append("text_below_minimum")
    if document["format"] == "html":
        if structure["heading_count"] < quality["minimum_headings"]:
            warnings.append("heading_count_below_minimum")
    else:
        if structure["text_page_ratio"] < quality["minimum_text_page_ratio"]:
            warnings.append("text_page_ratio_below_minimum")
    if locator_coverage < quality["minimum_locator_coverage"]:
        warnings.append("locator_coverage_below_minimum")
    if duplicate_ratio > 0.15:
        warnings.append("duplicate_block_ratio_above_15pct")
    status = "pass" if not warnings else "review"

    return {
        "document_id": document["document_id"],
        "publisher": document["publisher"],
        "format": document["format"],
        "source_sha256": document["sha256"],
        "status": status,
        **structure,
        **metrics,
        "block_count": len(blocks),
        "locator_coverage": round(locator_coverage, 4),
        "duplicate_block_ratio": round(duplicate_ratio, 4),
        "text_file": text_path.resolve().relative_to(Path.cwd().resolve()).as_posix(),
        "blocks_file": blocks_path.resolve().relative_to(Path.cwd().resolve()).as_posix(),
        "text_sha256": sha256_bytes(text_path.read_bytes()),
        "blocks_sha256": sha256_bytes(blocks_path.read_bytes()),
        "warnings": warnings,
    }

