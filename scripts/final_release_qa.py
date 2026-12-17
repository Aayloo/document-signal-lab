"""Final public-release QA for Document Signal Lab."""

from __future__ import annotations

import json
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
TRAINING_PAGE = Path(
    r"C:\Users\Xie Yulong\Desktop\职业发展可视化看板\apps\interview_training\index.html"
)
REQUIRED_ARTIFACTS = (
    "LICENSE",
    "site/index.html",
    "site/data.js",
    "reports/day14_browser_qa.json",
    "reports/day15_training_entry_qa.json",
    "docs/PRESENTATION_3_MIN_ZH.md",
    "docs/PRESENTATION_10_MIN_ZH.md",
    "docs/PRESENTATION_5_MIN_EN.md",
    "data_sources/monthly_signal_table_v1.json",
    "data_sources/overlay_requests_v1.json",
    "data_sources/backtest_integration_v1.json",
)
TEXT_SUFFIXES = {
    ".md",
    ".py",
    ".js",
    ".json",
    ".html",
    ".toml",
    ".yml",
    ".yaml",
}
SECRET_PATTERNS = {
    "github_token": re.compile(r"(?:ghp|github_pat)_[A-Za-z0-9_]{20,}"),
    "openai_style_key": re.compile(r"sk-[A-Za-z0-9_-]{20,}"),
    "private_key": re.compile(r"BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY"),
    "aws_secret": re.compile(r"AWS_SECRET_ACCESS_KEY\s*[:=]"),
    "credential_assignment": re.compile(
        r"(?i)(?:api[_-]?key|password|secret)\s*[:=]\s*['\"][^'\"]{8,}"
    ),
}
PRIVATE_TERMS = ("China Taiping", "太平金控", "再保险", "JEV", "System One")


def run(command: list[str], timeout: int = 120) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        command,
        cwd=ROOT,
        text=True,
        capture_output=True,
        timeout=timeout,
        check=False,
    )


def tracked_files() -> list[str]:
    result = run(["git", "ls-files"])
    if result.returncode != 0:
        raise RuntimeError(result.stderr or result.stdout)
    return [line for line in result.stdout.splitlines() if line]


def main() -> None:
    errors: list[str] = []
    details: dict[str, object] = {}

    tests = run([sys.executable, "-m", "pytest"])
    match = re.search(r"(\d+) passed", tests.stdout)
    test_count = int(match.group(1)) if match else 0
    details["tests"] = {
        "returncode": tests.returncode,
        "passed": test_count,
        "output": tests.stdout.strip(),
    }
    if tests.returncode != 0:
        errors.append("pytest failed")

    browser = run([sys.executable, "scripts/qa_research_page.py"], timeout=180)
    browser_report = json.loads(
        (ROOT / "reports" / "day14_browser_qa.json").read_text(encoding="utf-8")
    )
    details["browser_qa"] = {
        "returncode": browser.returncode,
        "status": browser_report["status"],
        "viewports": len(browser_report["reports"]),
    }
    if browser.returncode != 0 or browser_report["status"] != "pass":
        errors.append("browser QA failed")

    files = tracked_files()
    forbidden_paths = [
        path
        for path in files
        if path.startswith("data/") or path.startswith("tmp/") or path.endswith(".env")
    ]
    if forbidden_paths:
        errors.append("tracked private/generated paths")

    secret_hits = []
    private_term_hits = []
    for relative in files:
        path = ROOT / relative
        if path.suffix.lower() not in TEXT_SUFFIXES or not path.exists():
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        for name, pattern in SECRET_PATTERNS.items():
            if pattern.search(text):
                secret_hits.append({"path": relative, "pattern": name})
        # Tests intentionally store denylist terms to assert their absence.
        if not relative.startswith("tests/"):
            for term in PRIVATE_TERMS:
                if term in text:
                    private_term_hits.append({"path": relative, "term": term})
    if secret_hits:
        errors.append("secret-like content found")
    if private_term_hits:
        errors.append("potential employer/private identifiers found")
    details["tracked_files"] = len(files)
    details["forbidden_paths"] = forbidden_paths
    details["secret_hits"] = secret_hits
    details["private_term_hits"] = private_term_hits

    missing = [relative for relative in REQUIRED_ARTIFACTS if not (ROOT / relative).exists()]
    if missing:
        errors.append("required artifacts missing")
    details["missing_required_artifacts"] = missing

    training_html = TRAINING_PAGE.read_text(encoding="utf-8")
    training_marker = '03 · Document Signal Lab'
    training_href = "../../../../Documents/ChatGPT/面试/document-signal-lab/site/index.html"
    training_target = (
        TRAINING_PAGE.parent / training_href
    ).resolve()
    training_linked = training_marker in training_html and training_href in training_html
    details["training_entry"] = {
        "linked": training_linked,
        "target_exists": training_target.exists(),
        "target": str(training_target),
    }
    if not training_linked or not training_target.exists():
        errors.append("training-platform entry invalid")
    training_qa = json.loads(
        (ROOT / "reports" / "day15_training_entry_qa.json").read_text(
            encoding="utf-8"
        )
    )
    details["training_entry"]["browser_status"] = training_qa["status"]
    details["training_entry"]["browser_viewports"] = len(training_qa["reports"])
    if training_qa["status"] != "pass" or len(training_qa["reports"]) != 2:
        errors.append("training-platform browser QA failed")

    narrative_english = (ROOT / "docs" / "PRESENTATION_5_MIN_EN.md").read_text(
        encoding="utf-8"
    )
    narrative_three = (ROOT / "docs" / "PRESENTATION_3_MIN_ZH.md").read_text(
        encoding="utf-8"
    )
    narrative_ten = (ROOT / "docs" / "PRESENTATION_10_MIN_ZH.md").read_text(
        encoding="utf-8"
    )
    narrative_metrics = {
        "english_words": len(re.findall(r"[A-Za-z]+(?:['-][A-Za-z]+)?", narrative_english)),
        "zh_3_min_chars": len(narrative_three),
        "zh_10_min_chars": len(narrative_ten),
    }
    details["narratives"] = narrative_metrics
    if not 600 <= narrative_metrics["english_words"] <= 1000:
        errors.append("English presentation length outside 600-1000 words")
    if not 400 <= narrative_metrics["zh_3_min_chars"] <= 1500:
        errors.append("3-minute narrative length outside expected range")
    if not 1800 <= narrative_metrics["zh_10_min_chars"] <= 5000:
        errors.append("10-minute narrative length outside expected range")

    payload = {
        "schema_version": "final-release-qa-v1",
        "generated_at_utc": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "status": "pass" if not errors else "fail",
        "errors": errors,
        "details": details,
        "completion": "15/15 accepted milestones",
        "classification": "public_data_paper_research_not_live_pnl",
    }
    target = ROOT / "reports" / "day15_release_qa.json"
    target.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(payload, indent=2, ensure_ascii=False))
    if errors:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
