import unittest

from scripts.update_metrics_svg import (
    aggregate_languages,
    render_metrics_svg,
    weekly_totals,
)


class TestMetricsSvg(unittest.TestCase):
    def test_aggregate_languages_returns_sorted_percentages(self):
        repos = [
            {
                "name": "a",
                "visibility": "PUBLIC",
                "isFork": False,
                "isArchived": False,
                "languages": {
                    "edges": [
                        {"size": 700, "node": {"name": "Python", "color": "#3572A5"}},
                        {"size": 300, "node": {"name": "TypeScript", "color": "#3178C6"}},
                    ]
                },
            },
            {
                "name": "b",
                "visibility": "PUBLIC",
                "isFork": False,
                "isArchived": False,
                "languages": {
                    "edges": [
                        {"size": 500, "node": {"name": "Python", "color": "#3572A5"}},
                        {"size": 500, "node": {"name": "JavaScript", "color": "#f1e05a"}},
                    ]
                },
            },
        ]
        langs = aggregate_languages(repos, limit=6)
        self.assertEqual(langs[0]["name"], "Python")
        self.assertAlmostEqual(langs[0]["pct"], 60.0, places=1)
        self.assertAlmostEqual(sum(x["pct"] for x in langs), 100.0, places=1)

    def test_weekly_totals(self):
        weeks = [
            {"contributionDays": [{"contributionCount": 2}, {"contributionCount": 3}]},
            {"contributionDays": [{"contributionCount": 0}]},
        ]
        self.assertEqual(weekly_totals(weeks), [5, 0])

    def test_render_metrics_svg_is_safe_and_contains_data(self):
        data = {
            "count": 10,
            "stars": 12,
            "watchers": 3,
            "contributions": 514,
            "languages": [
                {"name": "Python", "color": "#3572A5", "pct": 70.0},
                {"name": "TypeScript", "color": "#3178C6", "pct": 30.0},
            ],
            "weekly": [1, 4, 2, 10, 6],
        }
        tokens = {
            "bg": "#0D1117",
            "surface": "#161B22",
            "border": "#30363D",
            "text": "#E6EDF3",
            "muted": "#8B949E",
            "accent": "#3DDC97",
        }
        svg = render_metrics_svg(data, tokens, updated_utc="2026-12-28 14:25 UTC", theme="dark")
        self.assertIn("<svg", svg)
        self.assertNotIn("<script", svg.lower())
        self.assertNotIn("foreignobject", svg.lower())
        self.assertIn("Python", svg)
        self.assertIn("70.0%", svg)
        self.assertIn("514", svg)


if __name__ == "__main__":
    unittest.main()
