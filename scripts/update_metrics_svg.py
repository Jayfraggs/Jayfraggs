"""Generate fast, theme-matched GitHub metrics SVGs via GraphQL (stdlib only, no Docker/Chromium)."""

from __future__ import annotations

import datetime as dt
import html
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

from scripts.update_catalog import filter_repos

GRAPHQL_URL = "https://api.github.com/graphql"

METRICS_QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays {
            contributionCount
          }
        }
      }
    }
    repositories(first: 100, ownerAffiliations: OWNER, orderBy: {field: PUSHED_AT, direction: DESC}) {
      nodes {
        name
        visibility
        isFork
        isArchived
        stargazerCount
        watchers {
          totalCount
        }
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
          edges {
            size
            node {
              name
              color
            }
          }
        }
      }
    }
  }
}
"""

MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, &quot;Liberation Mono&quot;, monospace"
SANS = "-apple-system, &quot;Segoe UI&quot;, Roboto, Helvetica, Arial, sans-serif"


def fetch_metrics_data(login: str, token: str) -> dict:
    payload = json.dumps({"query": METRICS_QUERY, "variables": {"login": login}}).encode("utf-8")
    req = urllib.request.Request(
        GRAPHQL_URL,
        data=payload,
        headers={
            "Authorization": f"bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": f"{login}-metrics-updater",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            body = json.loads(resp.read().decode("utf-8"))
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
        raise RuntimeError(f"GraphQL metrics request failed: {exc}") from exc

    if body.get("errors"):
        raise RuntimeError(f"GraphQL errors: {body['errors']}")
    user = (body.get("data") or {}).get("user")
    if not user:
        raise RuntimeError("Unexpected GraphQL response structure")
    return user


def aggregate_languages(repos: list[dict], *, limit: int = 6) -> list[dict]:
    totals: dict[str, dict] = {}
    for r in repos:
        edges = ((r.get("languages") or {}).get("edges")) or []
        for edge in edges:
            size = int(edge.get("size") or 0)
            node = edge.get("node") or {}
            name = node.get("name")
            if not name or size <= 0:
                continue
            entry = totals.setdefault(name, {"name": name, "color": node.get("color") or "#8B949E", "bytes": 0})
            entry["bytes"] += size

    grand = sum(v["bytes"] for v in totals.values())
    if grand <= 0:
        return []
    ordered = sorted(totals.values(), key=lambda x: x["bytes"], reverse=True)[:limit]
    return [
        {"name": item["name"], "color": item["color"], "pct": (item["bytes"] / grand) * 100.0}
        for item in ordered
    ]


def weekly_totals(weeks: list[dict]) -> list[int]:
    return [
        sum(int(day.get("contributionCount") or 0) for day in (w.get("contributionDays") or []))
        for w in weeks
    ]


def render_metrics_svg(data: dict, tokens: dict, *, updated_utc: str, theme: str = "dark") -> str:
    vw, vh = 640, 326
    bg = tokens["bg"]
    surface = tokens["surface"]
    border = tokens["border"]
    text = tokens["text"]
    muted = tokens["muted"]
    accent = tokens["accent"]

    # Language stacked bar (x=28..612, width 584)
    bar_x, bar_y, bar_w, bar_h = 28, 224, 584, 16
    bar_segments: list[str] = []
    langs = data.get("languages") or []
    total_pct = sum(l["pct"] for l in langs) or 100.0
    cur_x = float(bar_x)
    for l in langs:
        seg_w = (l["pct"] / total_pct) * bar_w
        if seg_w < 1.5:
            continue
        bar_segments.append(
            f'<rect x="{cur_x:.1f}" y="{bar_y}" width="{seg_w:.1f}" height="{bar_h}" fill="{html.escape(l["color"])}"/>'
        )
        cur_x += seg_w

    # Language legend (3 rows of 2 so names + percentages are huge and readable on phones!)
    legend_svg: list[str] = []
    for i, l in enumerate(langs[:6]):
        col = i % 2
        row = i // 2
        lx = 28 + col * 298
        ly = 266 + row * 24
        legend_svg.append(
            f'<circle cx="{lx + 6}" cy="{ly - 5}" r="5.5" fill="{html.escape(l["color"])}"/>'
            f'<text x="{lx + 18}" y="{ly}" style="font-family:{SANS};font-size:16px;font-weight:600;fill:{text};">{html.escape(l["name"])}</text>'
            f'<text x="{lx + 276}" y="{ly}" text-anchor="end" style="font-family:{MONO};font-size:15px;font-weight:600;fill:{muted};">{l["pct"]:.1f}%</text>'
        )

    # Full-width 52-week contribution sparkline (x=28..612, y=144..188)
    weeks = data.get("weekly") or []
    spark_svg: list[str] = []
    if weeks:
        max_v = max(weeks) or 1
        n = len(weeks)
        slot = 584 / max(n, 1)
        bw = max(4.0, slot * 0.68)
        for i, val in enumerate(weeks):
            bh = 4.0 if val == 0 else max(7.0, (val / max_v) * 44.0)
            bx = 28 + i * slot
            by = 188 - bh
            op = "0.22" if val == 0 else ("0.95" if val >= max_v * 0.6 else "0.58")
            spark_svg.append(
                f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bw:.1f}" height="{bh:.1f}" rx="1.6" fill="{accent}" fill-opacity="{op}"/>'
            )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {vw} {vh}" width="{vw}" height="{vh}" role="img" aria-label="GitHub metrics for Jayfraggs: {data['count']} repos, {data['stars']} stars, {data['watchers']} watchers, {data['contributions']} contributions in the past year">
  <title>Jayfraggs GitHub Metrics</title>
  <defs>
    <clipPath id="lang-clip-{theme}">
      <rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="8"/>
    </clipPath>
  </defs>
  <rect x="0.5" y="0.5" width="{vw - 1}" height="{vh - 1}" rx="14" fill="{bg}" stroke="{border}" stroke-width="1.2"/>
  <rect x="0" y="20" width="5" height="{vh - 40}" rx="2.5" fill="{accent}"/>

  <!-- Header -->
  <text x="28" y="38" style="font-family:{MONO};font-size:15px;font-weight:700;letter-spacing:0.06em;fill:{accent};">METRICS //</text>
  <text x="142" y="38" style="font-family:{MONO};font-size:16px;font-weight:700;fill:{text};">Public Telemetry</text>
  <text x="612" y="38" text-anchor="end" style="font-family:{MONO};font-size:12.5px;fill:{muted};">{html.escape(updated_utc)}</text>
  <line x1="28" y1="52" x2="612" y2="52" stroke="{border}" stroke-width="1" stroke-opacity="0.7"/>

  <!-- 4-column KPI row -->
  <text x="96" y="78" text-anchor="middle" style="font-family:{MONO};font-size:12px;font-weight:600;letter-spacing:0.06em;fill:{muted};">REPOS</text>
  <text x="96" y="114" text-anchor="middle" style="font-family:{MONO};font-size:34px;font-weight:700;fill:{text};">{data['count']}</text>

  <text x="244" y="78" text-anchor="middle" style="font-family:{MONO};font-size:12px;font-weight:600;letter-spacing:0.06em;fill:{muted};">STARS</text>
  <text x="244" y="114" text-anchor="middle" style="font-family:{MONO};font-size:34px;font-weight:700;fill:{accent};">{data['stars']}</text>

  <text x="392" y="78" text-anchor="middle" style="font-family:{MONO};font-size:12px;font-weight:600;letter-spacing:0.06em;fill:{muted};">WATCHERS</text>
  <text x="392" y="114" text-anchor="middle" style="font-family:{MONO};font-size:34px;font-weight:700;fill:{text};">{data['watchers']}</text>

  <text x="540" y="78" text-anchor="middle" style="font-family:{MONO};font-size:12px;font-weight:600;letter-spacing:0.06em;fill:{muted};">CONTRIBS</text>
  <text x="540" y="114" text-anchor="middle" style="font-family:{MONO};font-size:34px;font-weight:700;fill:{accent};">{data['contributions']}</text>

  <!-- Full-width 52-week sparkline -->
  <text x="28" y="140" style="font-family:{MONO};font-size:12px;font-weight:600;letter-spacing:0.06em;fill:{muted};">WEEKLY ACTIVITY (52 WEEKS)</text>
  <g aria-hidden="true">
    {"".join(spark_svg)}
  </g>

  <!-- Language breakdown -->
  <text x="28" y="214" style="font-family:{MONO};font-size:12px;font-weight:600;letter-spacing:0.06em;fill:{muted};">LANGUAGES BY CODE SIZE</text>
  <rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="8" fill="{surface}"/>
  <g clip-path="url(#lang-clip-{theme})">
    {"".join(bar_segments)}
  </g>
  {"".join(legend_svg)}
</svg>
"""


def main() -> int:
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if not token:
        print("ERROR: GITHUB_TOKEN is required", file=sys.stderr)
        return 1

    config = json.loads(Path("config/profile.json").read_text(encoding="utf-8"))
    out_dir = Path("build-metrics")
    out_dir.mkdir(parents=True, exist_ok=True)

    user = fetch_metrics_data(config["owner"], token)
    raw_repos = (user.get("repositories") or {}).get("nodes") or []
    kept = filter_repos(raw_repos, config)

    calendar = ((user.get("contributionsCollection") or {}).get("contributionCalendar")) or {}
    data = {
        "count": len(kept),
        "stars": sum(int(r.get("stargazerCount") or 0) for r in kept),
        "watchers": sum(int((r.get("watchers") or {}).get("totalCount") or 0) for r in kept),
        "contributions": int(calendar.get("totalContributions") or 0),
        "languages": aggregate_languages(kept, limit=6),
        "weekly": weekly_totals(calendar.get("weeks") or []),
    }

    updated_utc = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    tokens = config["design_tokens"]
    dark_svg = render_metrics_svg(data, tokens["dark"], updated_utc=updated_utc, theme="dark")
    light_svg = render_metrics_svg(data, tokens["light"], updated_utc=updated_utc, theme="light")

    (out_dir / "metrics-dark.svg").write_text(dark_svg, encoding="utf-8")
    (out_dir / "metrics-light.svg").write_text(light_svg, encoding="utf-8")
    (out_dir / "metrics.svg").write_text(dark_svg, encoding="utf-8")

    print(
        f"OK: generated metrics SVGs ({len(kept)} repos, {data['contributions']} contribs, "
        f"{len(data['languages'])} languages, {len(dark_svg)} bytes)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
