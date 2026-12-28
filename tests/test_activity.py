import unittest

from scripts.update_activity import (
    filter_and_format_events,
    render_activity_block,
)


class TestActivity(unittest.TestCase):
    def test_filters_bots_profile_repo_and_keeps_meaningful_events(self):
        events = [
            {
                "type": "PushEvent",
                "actor": {"login": "github-actions[bot]", "type": "Bot"},
                "repo": {"name": "Jayfraggs/caliper"},
                "created_at": "2026-12-28T01:00:00Z",
                "payload": {"size": 2},
            },
            {
                "type": "PushEvent",
                "actor": {"login": "Jayfraggs", "type": "User"},
                "repo": {"name": "Jayfraggs/Jayfraggs"},
                "created_at": "2026-12-28T02:00:00Z",
                "payload": {"size": 1},
            },
            {
                "type": "PushEvent",
                "actor": {"login": "Jayfraggs", "type": "User"},
                "repo": {"name": "Jayfraggs/caliper"},
                "created_at": "2026-12-27T10:00:00Z",
                "payload": {"commits": [{}, {}, {}]},
            },
            {
                "type": "PullRequestEvent",
                "actor": {"login": "Jayfraggs", "type": "User"},
                "repo": {"name": "Jayfraggs/md2site"},
                "created_at": "2026-12-26T10:00:00Z",
                "payload": {
                    "action": "closed",
                    "pull_request": {
                        "merged": True,
                        "title": "Fix <b>parser</b> | `edge`",
                        "html_url": "https://github.com/Jayfraggs/md2site/pull/12",
                    },
                },
            },
            {
                "type": "ReleaseEvent",
                "actor": {"login": "Jayfraggs", "type": "User"},
                "repo": {"name": "Jayfraggs/md2site"},
                "created_at": "2026-12-25T10:00:00Z",
                "payload": {
                    "release": {
                        "tag_name": "v1.0.0",
                        "html_url": "https://github.com/Jayfraggs/md2site/releases/tag/v1.0.0",
                    }
                },
            },
            {
                "type": "CreateEvent",
                "actor": {"login": "Jayfraggs", "type": "User"},
                "repo": {"name": "Jayfraggs/stepsolver"},
                "created_at": "2026-12-24T10:00:00Z",
                "payload": {"ref_type": "repository"},
            },
            {
                "type": "WatchEvent",  # ignored
                "actor": {"login": "Jayfraggs", "type": "User"},
                "repo": {"name": "Jayfraggs/other"},
                "created_at": "2026-12-23T10:00:00Z",
                "payload": {},
            },
            "malformed-event",
            {"type": "PushEvent"},
        ]
        lines = filter_and_format_events(events, profile_repo="Jayfraggs/Jayfraggs", limit=6)
        self.assertEqual(len(lines), 4)
        self.assertIn("pushed 3 commits to [caliper]", lines[0])
        self.assertIn("merged PR", lines[1])
        self.assertNotIn("<b>", lines[1])
        self.assertNotIn("|", lines[1])
        self.assertNotIn("`", lines[1])
        self.assertIn("released v1.0.0", lines[2])
        self.assertIn("created repository [stepsolver]", lines[3])

    def test_caps_at_six_events(self):
        events = [
            {
                "type": "PushEvent",
                "actor": {"login": "Jayfraggs", "type": "User"},
                "repo": {"name": f"Jayfraggs/r{i}"},
                "created_at": f"2026-12-{20 - i:02d}T10:00:00Z",
                "payload": {"size": 1},
            }
            for i in range(10)
        ]
        lines = filter_and_format_events(events, profile_repo="Jayfraggs/Jayfraggs", limit=6)
        self.assertEqual(len(lines), 6)

    def test_empty_feed_returns_none_to_preserve_previous_block(self):
        self.assertIsNone(render_activity_block([], updated_utc="2026-12-28 11:00 UTC"))

    def test_render_activity_block_includes_footer(self):
        lines = ["- 2026-12-27 · pushed 1 commit to [caliper](https://github.com/Jayfraggs/caliper)"]
        block = render_activity_block(lines, updated_utc="2026-12-28 11:00 UTC")
        self.assertIsNotNone(block)
        self.assertIn("Updated 2026-12-28 11:00 UTC", block)
        self.assertIn("public events feed can lag by hours", block)

    def test_modern_trimmed_payloads_and_deduplication(self):
        events = [
            {
                "type": "PushEvent",
                "actor": {"login": "Jayfraggs"},
                "repo": {"name": "Jayfraggs/shanefaux-framework"},
                "created_at": "2026-12-27T12:45:47Z",
                "payload": {"before": "aaa", "head": "bbb", "ref": "refs/heads/main"},
            },
            {
                "type": "PushEvent",
                "actor": {"login": "Jayfraggs"},
                "repo": {"name": "Jayfraggs/shanefaux-framework"},
                "created_at": "2026-12-27T06:45:10Z",
                "payload": {"before": "ccc", "head": "ddd", "ref": "refs/heads/main"},
            },
            {
                "type": "PullRequestEvent",
                "actor": {"login": "Jayfraggs"},
                "repo": {"name": "Jayfraggs/obsidian-mcp"},
                "created_at": "2026-12-26T10:10:50Z",
                "payload": {"action": "opened", "number": 4, "pull_request": {"number": 4}},
            },
        ]
        lines = filter_and_format_events(events, profile_repo="Jayfraggs/Jayfraggs", limit=6)
        self.assertEqual(len(lines), 2)
        self.assertIn("pushed to [shanefaux-framework]", lines[0])
        self.assertIn("[#4](https://github.com/Jayfraggs/obsidian-mcp/pull/4)", lines[1])


if __name__ == "__main__":
    unittest.main()
