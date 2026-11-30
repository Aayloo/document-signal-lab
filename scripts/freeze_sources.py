"""Download and fingerprint the fixed public-document set for Day 2."""

from __future__ import annotations

import argparse
import hashlib
import json
from datetime import date, datetime, time, timedelta, timezone
from io import BytesIO
from pathlib import Path
from typing import Any
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo

from pypdf import PdfReader


PROJECT_ROOT = Path(__file__).resolve().parents[1]
USER_AGENT = "DocumentSignalLab/0.1 public-research freeze"
ANNOTATION_FIELDS = (
    "market_stance",
    "inflation_focus",
    "rate_direction",
    "risk_appetite",
    "horizon",
)


def sha256_bytes(payload: bytes) -> str:
    return hashlib.sha256(payload).hexdigest()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def conservative_available_at(publication_date: str, timezone_name: str) -> str:
    """Use the first local midnight after the stated date, converted to UTC."""
    published = date.fromisoformat(publication_date)
    local_boundary = datetime.combine(
        published + timedelta(days=1),
        time.min,
        tzinfo=ZoneInfo(timezone_name),
    )
    return local_boundary.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")


def suffix_for(url: str, content_type: str) -> str:
    clean_type = content_type.split(";", 1)[0].strip().lower()
    if clean_type == "application/pdf" or url.lower().endswith(".pdf"):
        return ".pdf"
    if clean_type in {"text/html", "application/xhtml+xml"} or "html" in clean_type:
        return ".html"
    raise ValueError(f"Unsupported content type {content_type!r} for {url}")


def inspect_pdf(payload: bytes) -> dict[str, Any]:
    reader = PdfReader(BytesIO(payload))
    page_count = len(reader.pages)
    probe_indexes = sorted({0, page_count // 2, page_count - 1})
    extracted_chars = 0
    for index in probe_indexes:
        extracted_chars += len((reader.pages[index].extract_text() or "").strip())
    return {
        "page_count": page_count,
        "text_probe_pages": len(probe_indexes),
        "text_probe_chars": extracted_chars,
        "has_text_layer": extracted_chars >= 100,
    }


def inspect_html(payload: bytes) -> dict[str, Any]:
    text = payload.decode("utf-8", errors="replace")
    return {
        "has_text_layer": None,
        "html_bytes_utf8": len(payload),
        "html_contains_2025_or_2026": ("2025" in text or "2026" in text),
    }


def load_or_download(url: str, target: Path, timeout: int) -> tuple[bytes, str, int]:
    if target.exists():
        payload = target.read_bytes()
        content_type = "application/pdf" if target.suffix == ".pdf" else "text/html; charset=utf-8"
        return payload, content_type, 200

    request = Request(url, headers={"User-Agent": USER_AGENT})
    with urlopen(request, timeout=timeout) as response:
        status = response.status
        content_type = response.headers.get("Content-Type", "")
        payload = response.read()

    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(payload)
    return payload, content_type, status


def freeze(config_path: Path, output_dir: Path, timeout: int) -> dict[str, Any]:
    config = json.loads(config_path.read_text(encoding="utf-8"))
    documents = config["documents"]
    if not 10 <= len(documents) <= 20:
        raise ValueError("The frozen set must contain 10 to 20 documents.")

    ids = [item["document_id"] for item in documents]
    urls = [item["direct_url"] for item in documents]
    if len(ids) != len(set(ids)):
        raise ValueError("Document IDs must be unique.")
    if len(urls) != len(set(urls)):
        raise ValueError("Direct URLs must be unique.")

    retrieved_at = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
    frozen_documents = []
    for source in documents:
        url = source["direct_url"]
        expected_suffix = ".pdf" if url.lower().endswith(".pdf") else ".html"
        target = output_dir / f"{source['document_id']}{expected_suffix}"
        payload, initial_type, status = load_or_download(url, target, timeout)
        content_type = initial_type or ""
        suffix = suffix_for(url, content_type)
        if suffix != expected_suffix:
            raise ValueError(
                f"{source['document_id']} content type {content_type!r} "
                f"does not match expected suffix {expected_suffix}."
            )
        if status != 200:
            raise ValueError(f"{source['document_id']} returned HTTP {status}.")
        if not payload:
            raise ValueError(f"{source['document_id']} downloaded an empty file.")

        local_file = target.resolve().relative_to(PROJECT_ROOT.resolve()).as_posix()
        record = {
            **source,
            "status": "frozen",
            "format": "pdf" if suffix == ".pdf" else "html",
            "mime_type": content_type,
            "http_status": status,
            "retrieved_at_utc": retrieved_at,
            "bytes": len(payload),
            "sha256": sha256_file(target),
            "local_file": local_file,
            "raw_redistributed": False,
            "rights_status": "official_public_access_checked_raw_copy_local_only",
            "time_precision": "date_only_conservative",
            "available_at_utc": conservative_available_at(
                source["publication_date"], source["publication_timezone"]
            ),
            "availability_basis": "First local midnight after the official publication date; no unverified intraday time is assumed.",
            "text_route": "pdf_text_layer" if suffix == ".pdf" else "html",
            "required_fields": list(ANNOTATION_FIELDS),
            "field_extraction_status": "not_started_day2_scope",
        }
        record.update(inspect_pdf(payload) if suffix == ".pdf" else inspect_html(payload))
        frozen_documents.append(record)
        print(
            f"{record['document_id']}: {record['http_status']} "
            f"{record['bytes']} bytes sha256={record['sha256'][:12]} "
            f"route={record['text_route']}"
        )

    manifest = {
        "schema_version": "document-signal-manifest-v2",
        "as_of": "2026-11-30",
        "status": "frozen_public_sources",
        "candidate_count": len(frozen_documents),
        "frozen_count": len(frozen_documents),
        "source_config": config_path.resolve().relative_to(PROJECT_ROOT.resolve()).as_posix(),
        "source_config_sha256": sha256_file(config_path),
        "analysis_window": config["analysis_window"],
        "scope": {
            **config["rules"],
            "raw_local_directory": output_dir.resolve().relative_to(PROJECT_ROOT.resolve()).as_posix(),
            "raw_committed": False,
            "evidence_redistribution": "metadata, URLs, hashes and short excerpts only"
        },
        "documents": frozen_documents,
    }
    return manifest


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="configs/sources_v1.json")
    parser.add_argument("--manifest", default="data_sources/manifest.json")
    parser.add_argument("--output-dir", default="data/raw/frozen/2026-11-30")
    parser.add_argument("--timeout", type=int, default=60)
    args = parser.parse_args()

    config_path = (PROJECT_ROOT / args.config).resolve()
    manifest_path = (PROJECT_ROOT / args.manifest).resolve()
    output_dir = (PROJECT_ROOT / args.output_dir).resolve()

    manifest = freeze(config_path, output_dir, args.timeout)
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"Frozen {manifest['frozen_count']} public documents into {output_dir}")
    print(f"Manifest: {manifest_path}")


if __name__ == "__main__":
    main()

