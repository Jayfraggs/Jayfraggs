"""Validate profile README rules (line cap, allowed hosts, alt text, headings, markers)."""

from __future__ import annotations

import re
import sys
from pathlib import Path
from urllib.parse import urlparse

MAX_NON_GENERATED_LINES = 120
ALLOWED_IMAGE_HOSTS = {
    "img.shields.io",
}
OWN_RAW_PREFIX = "/Jayfraggs/Jayfraggs/"
REQUIRED_MARKERS = ("CATALOG", "STATS", "ACTIVITY", "SNAKE", "METRICS")

MARKER_RE = re.compile(r"^\s*<!--\s*([A-Z0-9_]+):(START|END)\s*-->\s*$")
MD_IMG_RE = re.compile(r"!\[([^\]]*)\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
HTML_IMG_RE = re.compile(r"<img\b([^>]*)>", re.IGNORECASE | re.DOTALL)
ATTR_SRC_RE = re.compile(r'\bsrc\s*=\s*["\']([^"\']+)["\']', re.IGNORECASE)
ATTR_ALT_RE = re.compile(r'\balt\s*=\s*["\']([^"\']*)["\']', re.IGNORECASE)
HEADING_RE = re.compile(r"^#{1,6}\s+(.+)$")
EMOJI_RE = re.compile(
    "["
    "\U0001F300-\U0001FAFF"
    "\U00002600-\U000027BF"
    "\U0001F1E6-\U0001F1FF"
    "]",
    flags=re.UNICODE,
)


def _is_allowed_image_url(url: str) -> bool:
    parsed = urlparse(url)
    if not parsed.scheme:
        return True  # relative path
    if parsed.scheme not in ("http", "https"):
        return False
    host = parsed.netloc.lower()
    if host in ALLOWED_IMAGE_HOSTS:
        return True
    if host == "raw.githubusercontent.com" and parsed.path.startswith(OWN_RAW_PREFIX):
        return True
    return False


def check_readme_content(content: str) -> list[str]:
    errors: list[str] = []
    lines = content.splitlines()

    # Track marker blocks and count non-generated lines
    open_marker: str | None = None
    seen_pairs: set[str] = set()
    non_generated_lines = 0

    for idx, line in enumerate(lines, start=1):
        m = MARKER_RE.match(line)
        if m:
            name, kind = m.group(1), m.group(2)
            if kind == "START":
                if open_marker is not None:
                    errors.append(f"Line {idx}: nested or unclosed marker {open_marker} before {name}:START")
                open_marker = name
            else:
                if open_marker != name:
                    errors.append(f"Line {idx}: unexpected marker {name}:END (open: {open_marker})")
                else:
                    seen_pairs.add(name)
                    open_marker = None
            continue

        if open_marker is None:
            non_generated_lines += 1
            hm = HEADING_RE.match(line)
            if hm and EMOJI_RE.search(hm.group(1)):
                errors.append(f"Line {idx}: emoji in heading is disallowed: {line.strip()}")

    if open_marker is not None:
        errors.append(f"Unclosed marker block: {open_marker}:START")

    for req in REQUIRED_MARKERS:
        if req not in seen_pairs:
            errors.append(f"Missing required marker block: {req}")

    if non_generated_lines > MAX_NON_GENERATED_LINES:
        errors.append(
            f"Non-generated line count exceeds cap ({non_generated_lines} > {MAX_NON_GENERATED_LINES})"
        )

    # Check Markdown images
    for alt, url in MD_IMG_RE.findall(content):
        if not alt.strip():
            errors.append(f"Markdown image missing alt text: {url}")
        if not _is_allowed_image_url(url):
            errors.append(f"Disallowed image host: {url}")

    # Check HTML <img> tags
    for attrs in HTML_IMG_RE.findall(content):
        src_m = ATTR_SRC_RE.search(attrs)
        alt_m = ATTR_ALT_RE.search(attrs)
        src = src_m.group(1) if src_m else "<missing src>"
        alt = alt_m.group(1) if alt_m else ""
        if not alt.strip():
            errors.append(f"HTML <img> missing alt text: {src}")
        if src_m and not _is_allowed_image_url(src):
            errors.append(f"Disallowed image host: {src}")

    return errors


def main(argv: list[str] | None = None) -> int:
    args = argv if argv is not None else sys.argv[1:]
    readme = Path(args[0]) if args else Path("README.md")
    if not readme.is_file():
        print(f"ERROR: file not found: {readme}", file=sys.stderr)
        return 1
    errors = check_readme_content(readme.read_text(encoding="utf-8"))
    if errors:
        for err in errors:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1
    print(f"OK: {readme} passed all README checks.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
