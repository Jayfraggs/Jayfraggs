"""Update open-source catalog, stats summary, and stats SVGs via GitHub GraphQL API (stdlib only)."""

from __future__ import annotations

import datetime as dt
import html
import json
import os
import re
import sys
import urllib.error
import urllib.request
from collections import Counter
from pathlib import Path

GRAPHQL_URL = "https://api.github.com/graphql"
RECENTLY_ADDED_DAYS = 60

REPOS_QUERY = """
query($login: String!, $cursor: String) {
  user(login: $login) {
    repositories(first: 100, after: $cursor, ownerAffiliations: OWNER, orderBy: {field: PUSHED_AT, direction: DESC}) {
      pageInfo {
        hasNextPage
        endCursor
      }
      nodes {
        name
        url
        description
        visibility
        isFork
        isArchived
        stargazerCount
        forkCount
        watchers {
          totalCount
        }
        primaryLanguage {
          name
        }
        pushedAt
        createdAt
        licenseInfo {
          spdxId
        }
        repositoryTopics(first: 10) {
          nodes {
            topic {
              name
            }
          }
        }
      }
    }
  }
}
"""


def fetch_all_repos(login: str, token: str) -> tuple[list[dict], int]:
    """Fetch all owner repositories using GraphQL pagination. Returns (repos, api_calls)."""
    repos: list[dict] = []
    cursor: str | None = None
    calls = 0

    while True:
        payload = json.dumps(
            {"query": REPOS_QUERY, "variables": {"login": login, "cursor": cursor}}
        ).encode("utf-8")
        req = urllib.request.Request(
            GRAPHQL_URL,
            data=payload,
            headers={
                "Authorization": f"bearer {token}",
                "Content-Type": "application/json",
                "User-Agent": f"{login}-profile-updater",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                body = json.loads(resp.read().decode("utf-8"))
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
            raise RuntimeError(f"GraphQL request failed: {exc}") from exc

        calls += 1
        if body.get("errors"):
            raise RuntimeError(f"GraphQL errors: {body['errors']}")

        conn = ((body.get("data") or {}).get("user") or {}).get("repositories")
        if not conn:
            raise RuntimeError("Unexpected GraphQL response structure")

        repos.extend(conn.get("nodes") or [])
        page = conn.get("pageInfo") or {}
        if not page.get("hasNextPage"):
            break
        cursor = page.get("endCursor")
        if calls >= 10:
            raise RuntimeError("Pagination safety cap reached (10 pages)")

    return repos, calls


def filter_repos(repos: list[dict], config: dict) -> list[dict]:
    profile_repo = config["profile_repo"].lower()
    extended_forks = {name.lower() for name in config.get("extended_forks", [])}
    exclude_archived = bool(config.get("exclude_archived", True))

    kept: list[dict] = []
    for r in repos:
        name = r.get("name", "")
        if r.get("visibility") != "PUBLIC":
            continue
        if name.lower() == profile_repo:
            continue
        if exclude_archived and r.get("isArchived"):
            continue
        if r.get("isFork") and name.lower() not in extended_forks:
            continue
        kept.append(r)
    return kept


def escape_md(text: str | None) -> str:
    if not text or not text.strip():
        return "No description"
    cleaned = " ".join(text.split())
    cleaned = html.escape(cleaned, quote=True)
    cleaned = cleaned.replace("|", "&#124;").replace("`", "'")
    cleaned = cleaned.replace("[", "\\[").replace("]", "\\]")
    return cleaned


def compute_stats(repos: list[dict]) -> dict:
    stars = sum(int(r.get("stargazerCount") or 0) for r in repos)
    watchers = sum(int((r.get("watchers") or {}).get("totalCount") or 0) for r in repos)
    lang_counts = Counter(
        (r.get("primaryLanguage") or {}).get("name")
        for r in repos
        if (r.get("primaryLanguage") or {}).get("name")
    )
    return {
        "count": len(repos),
        "stars": stars,
        "watchers": watchers,
        "top_languages": lang_counts.most_common(5),
    }


def update_seen_repos(
    repos: list[dict],
    existing_seen: dict[str, str],
    today: dt.date,
    *,
    is_seed: bool = False,
) -> tuple[dict[str, str], list[dict]]:
    updated = dict(existing_seen)
    today_iso = today.isoformat()
    newly_added: list[dict] = []

    for r in repos:
        name = r["name"]
        if name not in updated:
            if is_seed:
                updated[name] = "seed"
            else:
                updated[name] = today_iso
                newly_added.append(r)
        elif not is_seed and updated[name] != "seed":
            try:
                first_seen = dt.date.fromisoformat(updated[name])
                if 0 <= (today - first_seen).days <= RECENTLY_ADDED_DAYS:
                    newly_added.append(r)
            except ValueError:
                pass

    return updated, newly_added


def _format_repo_line(r: dict) -> str:
    name = r["name"]
    url = r.get("url") or f"https://github.com/Jayfraggs/{name}"
    desc = escape_md(r.get("description"))
    lang = (r.get("primaryLanguage") or {}).get("name") or "—"
    stars = int(r.get("stargazerCount") or 0)
    pushed = (r.get("pushedAt") or "")[:10] or "unknown"
    return f"- [{name}]({url}) — {desc} · {lang} · ★{stars} · updated {pushed}"


def render_stats_block(stats: dict, updated_utc: str) -> str:
    langs = ", ".join(f"{lang} ({n})" for lang, n in stats["top_languages"]) or "—"
    return (
        f"{stats['count']} open-source repositories · ★ {stats['stars']} · "
        f"watchers {stats['watchers']} · last updated {updated_utc}  \n"
        f"Top languages: {langs}"
    )


def render_catalog_block(repos: list[dict], newly_added: list[dict] | None = None) -> str:
    sorted_repos = sorted(repos, key=lambda r: r.get("pushedAt") or "", reverse=True)
    top = sorted_repos[:8]
    rest = sorted_repos[8:]

    parts: list[str] = []
    if newly_added:
        parts.append("**Recently added**")
        for r in newly_added:
            parts.append(_format_repo_line(r))
        parts.append("")

    for r in top:
        parts.append(_format_repo_line(r))

    if rest:
        parts.append("")
        parts.append("<details>")
        parts.append(f"<summary>More repositories ({len(rest)})</summary>")
        parts.append("")
        for r in rest:
            parts.append(_format_repo_line(r))
        parts.append("")
        parts.append("</details>")

    return "\n".join(parts)


def render_stats_svg(stats: dict, tokens: dict, updated_utc: str) -> str:
    bg = tokens["bg"]
    border = tokens["border"]
    text = tokens["text"]
    muted = tokens["muted"]
    accent = tokens["accent"]
    langs = ", ".join(f"{lang} ({n})" for lang, n in stats["top_languages"][:4]) or "—"

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 112" width="840" height="112" role="img" aria-label="Open-source summary: {stats['count']} repositories, {stats['stars']} stars, {stats['watchers']} watchers">
  <title>Jayfraggs Open-Source Stats</title>
  <style>
    .label {{ font-family: -apple-system, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; font-size: 13px; fill: {muted}; }}
    .value {{ font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, "Liberation Mono", monospace; font-size: 26px; font-weight: 700; fill: {text}; }}
    .meta {{ font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, "Liberation Mono", monospace; font-size: 12px; fill: {muted}; }}
  </style>
  <rect x="0.5" y="0.5" width="839" height="111" rx="8" fill="{bg}" stroke="{border}" stroke-width="1"/>
  <rect x="0" y="18" width="3" height="76" rx="1.5" fill="{accent}"/>
  <text x="32" y="42" class="label">Open-source repos</text>
  <text x="32" y="74" class="value">{stats['count']}</text>
  <text x="230" y="42" class="label">Stars</text>
  <text x="230" y="74" class="value">{stats['stars']}</text>
  <text x="390" y="42" class="label">Watchers</text>
  <text x="390" y="74" class="value">{stats['watchers']}</text>
  <text x="560" y="42" class="label">Top languages</text>
  <text x="560" y="68" class="meta">{html.escape(langs)}</text>
  <text x="32" y="98" class="meta">Updated {html.escape(updated_utc)}</text>
</svg>
"""


def replace_marker_block(content: str, marker: str, new_body: str) -> str:
    pattern = re.compile(
        rf"(<!--\s*{re.escape(marker)}:START\s*-->)(.*?)(<!--\s*{re.escape(marker)}:END\s*-->)",
        re.DOTALL,
    )
    if not pattern.search(content):
        raise ValueError(f"Marker block not found: {marker}")
    replacement = f"\\1\n{new_body}\n\\3"
    return pattern.sub(replacement, content, count=1)


def main() -> int:
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if not token:
        print("ERROR: GITHUB_TOKEN is required", file=sys.stderr)
        return 1

    config_path = Path("config/profile.json")
    readme_path = Path("README.md")
    seen_path = Path("data/seen-repos.json")
    build_dir = Path("build")

    config = json.loads(config_path.read_text(encoding="utf-8"))
    readme_before = readme_path.read_text(encoding="utf-8")

    try:
        all_repos, api_calls = fetch_all_repos(config["owner"], token)
    except RuntimeError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    kept = filter_repos(all_repos, config)
    stats = compute_stats(kept)

    is_seed = not seen_path.is_file()
    existing_seen = json.loads(seen_path.read_text(encoding="utf-8")) if not is_seed else {}
    today = dt.datetime.now(dt.timezone.utc).date()
    updated_seen, newly_added = update_seen_repos(kept, existing_seen, today, is_seed=is_seed)

    existing_stats_m = re.search(r"<!--\s*STATS:START\s*-->(.*?)<!--\s*STATS:END\s*-->", readme_before, re.DOTALL)
    existing_catalog_m = re.search(r"<!--\s*CATALOG:START\s*-->(.*?)<!--\s*CATALOG:END\s*-->", readme_before, re.DOTALL)
    updated_utc = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    stats_block = render_stats_block(stats, updated_utc)
    catalog_block = render_catalog_block(kept, newly_added)

    # Preserve previous timestamp if only the clock moved (zero-diff idempotence)
    def _strip_ts(s: str) -> str:
        return re.sub(r"last updated \d{4}-\d{2}-\d{2} \d{2}:\d{2} UTC", "last updated <TS>", s.strip())

    catalog_same = existing_catalog_m is not None and existing_catalog_m.group(1).strip() == catalog_block.strip()
    stats_same = existing_stats_m is not None and _strip_ts(existing_stats_m.group(1)) == _strip_ts(stats_block)

    if catalog_same and stats_same:
        readme_after = readme_before
    else:
        readme_after = replace_marker_block(readme_before, "STATS", stats_block)
        readme_after = replace_marker_block(readme_after, "CATALOG", catalog_block)

    seen_path.parent.mkdir(parents=True, exist_ok=True)
    seen_path.write_text(json.dumps(updated_seen, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    readme_path.write_text(readme_after, encoding="utf-8")

    build_dir.mkdir(parents=True, exist_ok=True)
    tokens = config["design_tokens"]
    (build_dir / "stats-dark.svg").write_text(
        render_stats_svg(stats, tokens["dark"], updated_utc), encoding="utf-8"
    )
    (build_dir / "stats-light.svg").write_text(
        render_stats_svg(stats, tokens["light"], updated_utc), encoding="utf-8"
    )

    print(
        f"OK: updated catalog ({stats['count']} repos, ★{stats['stars']}, "
        f"watchers {stats['watchers']}, {api_calls} GraphQL call(s))"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
