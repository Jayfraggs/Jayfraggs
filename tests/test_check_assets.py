import tempfile
import unittest
from pathlib import Path

from scripts.check_assets import check_assets_dir, check_svg_content


class TestCheckAssets(unittest.TestCase):
    def test_valid_svg_passes(self):
        svg = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 10"><rect width="100" height="10"/></svg>'
        errors = check_svg_content(svg, max_bytes=2048, name="divider-dark.svg")
        self.assertEqual(errors, [])

    def test_rejects_script_tag(self):
        svg = '<svg xmlns="http://www.w3.org/2000/svg"><SCRIPT>alert(1)</SCRIPT></svg>'
        errors = check_svg_content(svg, max_bytes=40960, name="banner-dark.svg")
        self.assertTrue(any("script" in e.lower() for e in errors))

    def test_rejects_foreign_object(self):
        svg = '<svg xmlns="http://www.w3.org/2000/svg"><foreignObject></foreignObject></svg>'
        errors = check_svg_content(svg, max_bytes=40960, name="banner-dark.svg")
        self.assertTrue(any("foreignobject" in e.lower() for e in errors))

    def test_rejects_external_urls(self):
        svg = '<svg xmlns="http://www.w3.org/2000/svg"><image href="https://example.com/a.png"/></svg>'
        errors = check_svg_content(svg, max_bytes=40960, name="banner-dark.svg")
        self.assertTrue(any("url" in e.lower() for e in errors))

    def test_allows_svg_namespace_only(self):
        svg = '<svg xmlns="http://www.w3.org/2000/svg"><text>http://bad.example</text></svg>'
        errors = check_svg_content(svg, max_bytes=40960, name="banner-dark.svg")
        self.assertTrue(any("url" in e.lower() for e in errors))

    def test_rejects_oversize_file(self):
        svg = '<svg xmlns="http://www.w3.org/2000/svg">' + ("a" * 3000) + "</svg>"
        errors = check_svg_content(svg, max_bytes=2048, name="divider-light.svg")
        self.assertTrue(any("budget" in e.lower() for e in errors))

    def test_directory_check_skips_metrics_svg_in_total_budget(self):
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            (d / "banner-dark.svg").write_text(
                '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 280"></svg>',
                encoding="utf-8",
            )
            (d / "divider-dark.svg").write_text(
                '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 2"></svg>',
                encoding="utf-8",
            )
            # Large metrics SVG is checked separately (150 KB cap), excluded from 300 KB non-metrics cap
            (d / "metrics.svg").write_text(
                '<svg xmlns="http://www.w3.org/2000/svg">' + ("x" * 100000) + "</svg>",
                encoding="utf-8",
            )
            errors = check_assets_dir(d)
            self.assertEqual(errors, [])

    def test_directory_check_rejects_oversize_metrics_svg(self):
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            (d / "metrics.svg").write_text(
                '<svg xmlns="http://www.w3.org/2000/svg">' + ("x" * 160000) + "</svg>",
                encoding="utf-8",
            )
            errors = check_assets_dir(d)
            self.assertTrue(any("metrics.svg" in e for e in errors))


if __name__ == "__main__":
    unittest.main()
