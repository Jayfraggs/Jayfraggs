import datetime as dt
import tempfile
import unittest
from pathlib import Path

from scripts.update_catalog import (
    compute_stats,
    escape_md,
    filter_repos,
    render_catalog_block,
    render_stats_block,
    render_stats_svg,
    replace_marker_block,
    update_seen_repos,
)


def make_repo(
    name: str,
    *,
    visibility: str = "PUBLIC",
    is_fork: bool = False,
    is_archived: bool = False,
    description: str | None = "A repo",
    stars: int = 1,
    watchers: int = 0,
    language: str | None = "Python",
    pushed_at: str = "2026-12-27T00:00:00Z",
) -> dict:
    return {
        "name": name,
        "url": f"https://github.com/Jayfraggs/{name}",
        "description": description,
        "visibility": visibility,
        "isFork": is_fork,
        "isArchived": is_archived,
        "stargazerCount": stars,
        "forkCount": 0,
        "watchers": {"totalCount": watchers},
        "primaryLanguage": {"name": language} if language else None,
        "pushedAt": pushed_at,
        "createdAt": "2026-06-01T00:00:00Z",
        "licenseInfo": {"spdxId": "MIT"},
        "repositoryTopics": {"nodes": []},
    }


CONFIG = {
    "owner": "Jayfraggs",
    "profile_repo": "Jayfraggs",
    "extended_forks": ["allowed-fork"],
    "exclude_archived": True,
    "design_tokens": {
        "dark": {"bg": "#0D1117", "surface": "#161B22", "border": "#30363D", "text": "#E6EDF3", "muted": "#8B949E", "accent": "#3DDC97"},
        "light": {"bg": "#FFFFFF", "surface": "#F6F8FA", "border": "#D0D7DE", "text": "#1F2328", "muted": "#59636E", "accent": "#0B7A52"},
    },
}


class TestCatalog(unittest.TestCase):
    def test_filter_rules(self):
        repos = [
            make_repo("private-one", visibility="PRIVATE"),
            make_repo("normal"),
            make_repo("plain-fork", is_fork=True),
            make_repo("allowed-fork", is_fork=True),
            make_repo("archived-one", is_archived=True),
            make_repo("Jayfraggs"),
        ]
        filtered = filter_repos(repos, CONFIG)
        self.assertEqual([r["name"] for r in filtered], ["normal", "allowed-fork"])

        cfg_inc_arch = {**CONFIG, "exclude_archived": False}
        filtered_arch = filter_repos(repos, cfg_inc_arch)
        self.assertEqual([r["name"] for r in filtered_arch], ["normal", "allowed-fork", "archived-one"])

    def test_escape_md_handles_special_chars_and_empty(self):
        self.assertEqual(escape_md(None), "No description")
        self.assertEqual(escape_md("   "), "No description")
        escaped = escape_md("<b>foo</b> | `bar`")
        self.assertNotIn("<b>", escaped)
        self.assertNotIn("|", escaped)
        self.assertNotIn("`", escaped)

    def test_compute_stats_and_top_languages(self):
        repos = [
            make_repo("r1", stars=3, watchers=1, language="Python"),
            make_repo("r2", stars=2, watchers=0, language="Python"),
            make_repo("r3", stars=1, watchers=2, language="TypeScript"),
            make_repo("r4", stars=0, watchers=0, language=None),
        ]
        stats = compute_stats(repos)
        self.assertEqual(stats["count"], 4)
        self.assertEqual(stats["stars"], 6)
        self.assertEqual(stats["watchers"], 3)
        self.assertEqual(stats["top_languages"][0], ("Python", 2))
        self.assertEqual(stats["top_languages"][1], ("TypeScript", 1))

    def test_first_run_seeds_without_marking_new(self):
        repos = [make_repo("a"), make_repo("b")]
        today = dt.date(2026, 12, 28)
        seen, newly = update_seen_repos(repos, existing_seen={}, today=today, is_seed=True)
        self.assertEqual(set(seen.keys()), {"a", "b"})
        self.assertEqual(newly, [])

        # Second run with a new repo "c" marks only "c" as newly open-sourced
        repos2 = repos + [make_repo("c")]
        seen2, newly2 = update_seen_repos(repos2, existing_seen=seen, today=today, is_seed=False)
        self.assertEqual([r["name"] for r in newly2], ["c"])
        self.assertEqual(seen2["c"], "2026-12-28")

        # Still shown at day 30, hidden after 61 days
        mid = today + dt.timedelta(days=30)
        _, newly_mid = update_seen_repos(repos2, existing_seen=seen2, today=mid, is_seed=False)
        self.assertEqual([r["name"] for r in newly_mid], ["c"])

        later = today + dt.timedelta(days=61)
        _, newly3 = update_seen_repos(repos2, existing_seen=seen2, today=later, is_seed=False)
        self.assertEqual(newly3, [])

    def test_catalog_rendering_top_8_and_details(self):
        repos = [make_repo(f"repo-{i}", pushed_at=f"2026-12-{10 + i:02d}T00:00:00Z") for i in range(10)]
        block = render_catalog_block(repos, newly_added=[repos[9]])
        self.assertIn("Recently added", block)
        self.assertIn("repo-9", block)
        self.assertIn("<details>", block)
        self.assertIn("repo-0", block)

    def test_replace_marker_block_is_idempotent(self):
        readme = "Head\n<!-- STATS:START -->\nold\n<!-- STATS:END -->\nTail\n"
        stats = compute_stats([make_repo("r1", stars=5, watchers=2)])
        new_block = render_stats_block(stats, updated_utc="2026-12-28 11:00 UTC")
        once = replace_marker_block(readme, "STATS", new_block)
        twice = replace_marker_block(once, "STATS", new_block)
        self.assertEqual(once, twice)
        self.assertIn("1 open-source repositories", once)

    def test_stats_svg_generation(self):
        stats = compute_stats([make_repo("r1", stars=5, watchers=2)])
        svg = render_stats_svg(stats, CONFIG["design_tokens"]["dark"], updated_utc="2026-12-28 11:00 UTC")
        self.assertIn("<svg", svg)
        self.assertNotIn("<script", svg.lower())
        self.assertNotIn("foreignobject", svg.lower())


if __name__ == "__main__":
    unittest.main()
