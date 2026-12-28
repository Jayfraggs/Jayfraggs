"""Update recent public GitHub activity in README.md (stdlib only, no third-party action)."""

from __future__ import annotations

import datetime as dt
import html
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

from scripts.update_catalog import replace_marker_block


def _escape_text(text: str) -> str:
    cleaned = " ".join(text.split())
    cleaned = html.escape(cleaned, quote=True)
    cleaned = cleaned.replace("|", "&#124;").replace("`", "'")
    cleaned = cleaned.replace("[", "\\[").replace("]", "\\]")
    return cleaned


def fetch_public_events(login: str, token: str | None = None) -> list[dict]:
    url = f"https://api.github.com/users/{login}/events/public?per_page=100"
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": f"{login}-profile-updater",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers, method="GET")
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
        raise RuntimeError(f"Events API request failed: {exc}") from exc
    if not isinstance(data, list):
        raise RuntimeError("Unexpected Events API response (expected list)")
    return data


def filter_and_format_events(events: list, *, profile_repo: str, limit: int = 6) -> list[str]:
    profile_lower = profile_repo.lower()
    lines: list[str] = []
    seen: set[str] = set()

    valid_events = [ev for ev in events if isinstance(ev, dict)]
    valid_events.sort(key=lambda e: str(e.get("created_at") or ""), reverse=True)

    for ev in valid_events:
        if len(lines) >= limit:
            break

        actor = ev.get("actor") or {}
        if not isinstance(actor, dict):
            continue
        login = str(actor.get("login") or "")
        actor_type = str(actor.get("type") or "")
        if actor_type.lower() == "bot" or login.lower().endswith("[bot]"):
            continue

        repo = ev.get("repo") or {}
        if not isinstance(repo, dict):
            continue
        full_name = str(repo.get("name") or "")
        if not full_name or full_name.lower() == profile_lower:
            continue

        date = str(ev.get("created_at") or "")[:10]
        if not date:
            continue

        short_name = full_name.split("/")[-1]
        repo_url = f"https://github.com/{full_name}"
        payload = ev.get("payload") or {}
        if not isinstance(payload, dict):
            continue

        ev_type = ev.get("type")
        line: str | None = None
        if ev_type == "PushEvent":
            commits = payload.get("commits")
            raw_size = payload.get("size")
            if isinstance(commits, list) and commits:
                count = len(commits)
                noun = "commit" if count == 1 else "commits"
                line = f"- {date} · pushed {count} {noun} to [{short_name}]({repo_url})"
            elif raw_size is not None and int(raw_size) > 0:
                count = int(raw_size)
                noun = "commit" if count == 1 else "commits"
                line = f"- {date} · pushed {count} {noun} to [{short_name}]({repo_url})"
            elif payload.get("head") or payload.get("ref"):
                line = f"- {date} · pushed to [{short_name}]({repo_url})"
        elif ev_type == "PullRequestEvent":
            action = str(payload.get("action") or "")
            pr = payload.get("pull_request") or {}
            if not isinstance(pr, dict):
                continue
            merged = bool(pr.get("merged"))
            if action == "opened":
                verb = "opened PR"
            elif action == "closed" and merged:
                verb = "merged PR"
            else:
                continue
            number = payload.get("number") or pr.get("number")
            raw_title = pr.get("title")
            label = _escape_text(str(raw_title)) if raw_title else (f"#{number}" if number else "PR")
            pr_url = str(pr.get("html_url") or (f"{repo_url}/pull/{number}" if number else repo_url))
            line = f"- {date} · {verb} [{label}]({pr_url}) in [{short_name}]({repo_url})"
        elif ev_type == "ReleaseEvent":
            rel = payload.get("release") or {}
            if not isinstance(rel, dict):
                continue
            tag = _escape_text(str(rel.get("tag_name") or "release"))
            rel_url = str(rel.get("html_url") or repo_url)
            line = f"- {date} · released {tag} on [{short_name}]({rel_url})"
        elif ev_type == "CreateEvent" and payload.get("ref_type") == "repository":
            line = f"- {date} · created repository [{short_name}]({repo_url})"

        if line and line not in seen:
            seen.add(line)
            lines.append(line)

    return lines


def _extract_event_lines(readme: str) -> list[str]:
    import re
    m = re.search(r"<!--\s*ACTIVITY:START\s*-->(.*?)<!--\s*ACTIVITY:END\s*-->", readme, re.DOTALL)
    if not m:
        return []
    return [ln for ln in m.group(1).splitlines() if ln.startswith("- ")]


def render_activity_block(lines: list[str], *, updated_utc: str) -> str | None:
    if not lines:
        return None
    footer = f"\n*Updated {updated_utc}. GitHub's public events feed can lag by hours.*"
    return "\n".join(lines) + "\n" + footer


def main() -> int:
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    config = json.loads(Path("config/profile.json").read_text(encoding="utf-8"))
    readme_path = Path("README.md")
    owner = config["owner"]
    profile_repo = f"{owner}/{config['profile_repo']}"

    try:
        events = fetch_public_events(owner, token=token)
    except RuntimeError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    lines = filter_and_format_events(events, profile_repo=profile_repo, limit=6)
    readme = readme_path.read_text(encoding="utf-8")
    if lines and lines == _extract_event_lines(readme):
        print("OK: ACTIVITY block unchanged; keeping previous timestamp.")
        return 0

    updated_utc = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    block = render_activity_block(lines, updated_utc=updated_utc)
    if block is None:
        print("OK: no meaningful public events returned; keeping previous ACTIVITY block.")
        return 0

    updated = replace_marker_block(readme, "ACTIVITY", block)
    readme_path.write_text(updated, encoding="utf-8")
    print(f"OK: updated ACTIVITY block with {len(lines)} event(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
