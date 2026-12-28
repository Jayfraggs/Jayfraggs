"""Validate SVG safety constraints and byte budgets for profile assets."""

from __future__ import annotations

import re
import sys
from pathlib import Path

ALLOWED_URLS = {"http://www.w3.org/2000/svg"}
URL_PATTERN = re.compile(r"https?://[^\s\"'<>)]+", re.IGNORECASE)

BANNER_MAX_BYTES = 40 * 1024
DIVIDER_MAX_BYTES = 2 * 1024
METRICS_MAX_BYTES = 150 * 1024
TOTAL_NON_METRICS_MAX_BYTES = 300 * 1024


def budget_for(name: str) -> int | None:
    lower = name.lower()
    if lower.startswith("banner-") and lower.endswith(".svg"):
        return BANNER_MAX_BYTES
    if lower.startswith("divider-") and lower.endswith(".svg"):
        return DIVIDER_MAX_BYTES
    if lower == "metrics.svg":
        return METRICS_MAX_BYTES
    return None


def check_svg_content(content: str, max_bytes: int | None = None, name: str = "<svg>") -> list[str]:
    errors: list[str] = []
    lower = content.lower()

    if "<script" in lower:
        errors.append(f"{name}: forbidden <script> tag detected")
    if "foreignobject" in lower:
        errors.append(f"{name}: forbidden foreignObject detected")

    for url in URL_PATTERN.findall(content):
        if url not in ALLOWED_URLS:
            errors.append(f"{name}: forbidden external URL detected: {url}")

    size = len(content.encode("utf-8"))
    if max_bytes is not None and size > max_bytes:
        errors.append(f"{name}: exceeds byte budget ({size} > {max_bytes})")

    return errors


def check_assets_dir(assets_dir: Path) -> list[str]:
    errors: list[str] = []
    if not assets_dir.is_dir():
        return [f"Assets directory not found: {assets_dir}"]

    total_non_metrics = 0
    for path in sorted(assets_dir.rglob("*")):
        if not path.is_file():
            continue
        size = path.stat().st_size
        if path.name.lower() != "metrics.svg":
            total_non_metrics += size

        if path.suffix.lower() == ".svg":
            content = path.read_text(encoding="utf-8")
            errors.extend(check_svg_content(content, max_bytes=budget_for(path.name), name=path.name))

    if total_non_metrics > TOTAL_NON_METRICS_MAX_BYTES:
        errors.append(
            f"assets/: total non-metrics size exceeds budget ({total_non_metrics} > {TOTAL_NON_METRICS_MAX_BYTES})"
        )

    return errors


def main(argv: list[str] | None = None) -> int:
    args = argv if argv is not None else sys.argv[1:]
    assets_dir = Path(args[0]) if args else Path("assets")
    errors = check_assets_dir(assets_dir)
    if errors:
        for err in errors:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1
    print(f"OK: {assets_dir} passed all SVG safety and budget checks.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
