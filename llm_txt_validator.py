#!/usr/bin/env python3
"""
LLM.txt Validator — Validate LLM.txt files for AI Visibility best practices.

Usage:
    python llm_txt_validator.py https://example.com/llms.txt
    python llm_txt_validator.py ./llms.txt
    python llm_txt_validator.py --help

By Booster Engine — https://booster-engine.pl
"""

import sys
import re
import argparse
from pathlib import Path
from urllib.parse import urlparse

try:
    import requests
    HAS_REQUESTS = True
except ImportError:
    HAS_REQUESTS = False


# ─── Validation Rules ───────────────────────────────────────────────

RULES = {
    "R01": "File must not be empty",
    "R02": "File must use UTF-8 encoding",
    "R03": "File must not exceed 100KB",
    "R04": "File must have a title (line starting with #)",
    "R05": "File must have a description (line starting with >)",
    "R06": "File must have at least one section (##)",
    "R07": "File must not contain HTML tags",
    "R08": "File must not contain JavaScript",
    "R09": "Title should not exceed 100 characters",
    "R10": "Description should not exceed 500 characters",
    "R11": "File should have at least 100 characters of content",
    "R12": "File should have links (http:// or https://)",
    "R13": "Sections should have content (not empty)",
    "R14": "File should not have excessive blank lines (>3 consecutive)",
    "R15": "File should be accessible at /llms.txt path",
}

BEST_PRACTICES = {
    "BP01": "Include a Products/Services section",
    "BP02": "Include a Topics/Expertise section",
    "BP03": "Include a Links section with website URL",
    "BP04": "Keep file between 500-2000 words",
    "BP05": "Use consistent entity naming",
}


class ValidationResult:
    def __init__(self):
        self.passed = []
        self.failed = []
        self.warnings = []
        self.info = []

    @property
    def score(self):
        total = len(self.passed) + len(self.failed)
        if total == 0:
            return 0
        return round((len(self.passed) / total) * 100)

    @property
    def is_valid(self):
        # Critical rules: R01, R04, R06
        critical_fails = [f for f in self.failed if f[0] in ("R01", "R04", "R06")]
        return len(critical_fails) == 0


def fetch_content(source: str):
    """Fetch content from URL or file path. Returns (content, error)."""

    # URL
    if source.startswith("http://") or source.startswith("https://"):
        if not HAS_REQUESTS:
            return "", "requests library not installed. Run: pip install requests"
        try:
            resp = requests.get(source, timeout=10, headers={
                "User-Agent": "LLM-txt-Validator/1.0 (+https://github.com/booster-engine/llm-txt-validator)"
            })
            if resp.status_code != 200:
                return "", f"HTTP {resp.status_code} — file not accessible"
            return resp.text, None
        except requests.RequestException as e:
            return "", f"Request failed: {e}"

    # File path
    path = Path(source)
    if not path.exists():
        return "", f"File not found: {source}"
    try:
        return path.read_text(encoding="utf-8"), None
    except UnicodeDecodeError:
        return "", "File is not valid UTF-8"


def validate(content: str, source: str = "") -> ValidationResult:
    """Validate LLM.txt content against all rules."""

    result = ValidationResult()

    # R01: Not empty
    if not content.strip():
        result.failed.append(("R01", RULES["R01"]))
        return result
    result.passed.append(("R01", RULES["R01"]))

    # R02: UTF-8 (already decoded if we got here)
    result.passed.append(("R02", RULES["R02"]))

    # R03: Size limit (100KB)
    size_bytes = len(content.encode("utf-8"))
    if size_bytes > 100_000:
        result.failed.append(("R03", f"{RULES['R03']} (current: {size_bytes:,} bytes)"))
    else:
        result.passed.append(("R03", RULES["R03"]))
        result.info.append(("INFO", f"File size: {size_bytes:,} bytes"))

    lines = content.split("\n")

    # R04: Title line (# ...)
    title_lines = [l for l in lines if l.strip().startswith("# ") and not l.strip().startswith("## ")]
    if not title_lines:
        result.failed.append(("R04", RULES["R04"]))
    else:
        result.passed.append(("R04", RULES["R04"]))
        title = title_lines[0].strip().lstrip("# ").strip()
        result.info.append(("TITLE", title))

        # R09: Title length
        if len(title) > 100:
            result.warnings.append(("R09", f"{RULES['R09']} (current: {len(title)} chars)"))
        else:
            result.passed.append(("R09", RULES["R09"]))

    # R05: Description (> ...)
    desc_lines = [l for l in lines if l.strip().startswith("> ")]
    if not desc_lines:
        result.failed.append(("R05", RULES["R05"]))
    else:
        result.passed.append(("R05", RULES["R05"]))
        desc = desc_lines[0].strip().lstrip("> ").strip()

        # R10: Description length
        if len(desc) > 500:
            result.warnings.append(("R10", f"{RULES['R10']} (current: {len(desc)} chars)"))
        else:
            result.passed.append(("R10", RULES["R10"]))

    # R06: At least one section (##)
    sections = [l for l in lines if l.strip().startswith("## ")]
    if not sections:
        result.failed.append(("R06", RULES["R06"]))
    else:
        result.passed.append(("R06", RULES["R06"]))
        result.info.append(("SECTIONS", f"{len(sections)} sections found"))
        for s in sections:
            result.info.append(("  →", s.strip().lstrip("## ").strip()))

    # R07: No HTML
    html_pattern = re.compile(r"<\s*(div|span|p|a|img|script|style|table|form|input|button|iframe)\b", re.IGNORECASE)
    if html_pattern.search(content):
        result.failed.append(("R07", RULES["R07"]))
    else:
        result.passed.append(("R07", RULES["R07"]))

    # R08: No JavaScript
    js_patterns = [r"<script", r"javascript:", r"document\.", r"window\.", r"addEventListener"]
    has_js = any(re.search(p, content, re.IGNORECASE) for p in js_patterns)
    if has_js:
        result.failed.append(("R08", RULES["R08"]))
    else:
        result.passed.append(("R08", RULES["R08"]))

    # R11: Minimum content
    text_content = re.sub(r"[#>*\-\[\]\(\)\n\r]", "", content).strip()
    if len(text_content) < 100:
        result.warnings.append(("R11", f"{RULES['R11']} (current: {len(text_content)} chars)"))
    else:
        result.passed.append(("R11", RULES["R11"]))

    # R12: Has links
    if "http://" in content or "https://" in content:
        result.passed.append(("R12", RULES["R12"]))
    else:
        result.warnings.append(("R12", RULES["R12"]))

    # R13: Sections not empty
    empty_sections = 0
    in_section = False
    section_content = ""
    for line in lines:
        if line.strip().startswith("## "):
            if in_section and not section_content.strip():
                empty_sections += 1
            in_section = True
            section_content = ""
        elif in_section:
            section_content += line
    if in_section and not section_content.strip():
        empty_sections += 1

    if empty_sections > 0:
        result.warnings.append(("R13", f"{RULES['R13']} ({empty_sections} empty)"))
    else:
        result.passed.append(("R13", RULES["R13"]))

    # R14: Excessive blank lines
    if "\n\n\n\n" in content:
        result.warnings.append(("R14", RULES["R14"]))
    else:
        result.passed.append(("R14", RULES["R14"]))

    # R15: Correct path (only for URLs)
    if source.startswith("http"):
        parsed = urlparse(source)
        if parsed.path.rstrip("/") in ("/llms.txt", "/llm.txt"):
            result.passed.append(("R15", RULES["R15"]))
        else:
            result.warnings.append(("R15", f"{RULES['R15']} (current path: {parsed.path})"))

    # ─── Best Practices ───
    content_lower = content.lower()

    # BP01: Products section
    if any(kw in content_lower for kw in ["## product", "## service", "## offering", "## tool"]):
        result.passed.append(("BP01", BEST_PRACTICES["BP01"]))
    else:
        result.warnings.append(("BP01", BEST_PRACTICES["BP01"]))

    # BP02: Topics section
    if any(kw in content_lower for kw in ["## topic", "## expert", "## area", "## focus"]):
        result.passed.append(("BP02", BEST_PRACTICES["BP02"]))
    else:
        result.warnings.append(("BP02", BEST_PRACTICES["BP02"]))

    # BP03: Links section
    if "## link" in content_lower or "## url" in content_lower or "## resource" in content_lower:
        result.passed.append(("BP03", BEST_PRACTICES["BP03"]))
    else:
        result.warnings.append(("BP03", BEST_PRACTICES["BP03"]))

    # BP04: Word count
    words = len(content.split())
    result.info.append(("WORDS", f"{words} words"))
    if 500 <= words <= 2000:
        result.passed.append(("BP04", BEST_PRACTICES["BP04"]))
    else:
        result.warnings.append(("BP04", f"{BEST_PRACTICES['BP04']} (current: {words} words)"))

    return result


def print_result(result: ValidationResult, source: str):
    """Pretty-print validation results."""

    print()
    print("=" * 60)
    print("  LLM.txt Validator — by Booster Engine")
    print("=" * 60)
    print(f"  Source: {source}")
    print()

    # Info
    for code, msg in result.info:
        print(f"  ℹ️  {code}: {msg}")
    print()

    # Passed
    if result.passed:
        print(f"  ✅ PASSED ({len(result.passed)})")
        for code, msg in result.passed:
            print(f"     {code}: {msg}")
        print()

    # Warnings
    if result.warnings:
        print(f"  ⚠️  WARNINGS ({len(result.warnings)})")
        for code, msg in result.warnings:
            print(f"     {code}: {msg}")
        print()

    # Failed
    if result.failed:
        print(f"  ❌ FAILED ({len(result.failed)})")
        for code, msg in result.failed:
            print(f"     {code}: {msg}")
        print()

    # Summary
    print("─" * 60)
    status = "✅ VALID" if result.is_valid else "❌ INVALID"
    print(f"  Score: {result.score}/100  |  Status: {status}")
    print(f"  Passed: {len(result.passed)}  |  Warnings: {len(result.warnings)}  |  Failed: {len(result.failed)}")
    print("─" * 60)
    print()


def main():
    parser = argparse.ArgumentParser(
        description="Validate LLM.txt files for AI Visibility best practices",
        epilog="By Booster Engine — https://booster-engine.pl"
    )
    parser.add_argument("source", help="URL or file path to validate (e.g., https://example.com/llms.txt or ./llms.txt)")
    parser.add_argument("--json", action="store_true", help="Output results as JSON")
    parser.add_argument("--quiet", action="store_true", help="Only output score and status")

    args = parser.parse_args()

    # Fetch
    content, error = fetch_content(args.source)
    if error:
        print(f"\n  ❌ Error: {error}\n")
        sys.exit(1)

    # Validate
    result = validate(content, args.source)

    # Output
    if args.json:
        import json
        output = {
            "source": args.source,
            "score": result.score,
            "valid": result.is_valid,
            "passed": [{"code": c, "message": m} for c, m in result.passed],
            "warnings": [{"code": c, "message": m} for c, m in result.warnings],
            "failed": [{"code": c, "message": m} for c, m in result.failed],
            "info": [{"key": c, "value": m} for c, m in result.info],
        }
        print(json.dumps(output, indent=2, ensure_ascii=False))
    elif args.quiet:
        status = "VALID" if result.is_valid else "INVALID"
        print(f"{result.score}/100 {status}")
    else:
        print_result(result, args.source)

    sys.exit(0 if result.is_valid else 1)


if __name__ == "__main__":
    main()
