import unittest

from scripts.check_readme import check_readme_content


VALID_README = """<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/banner-dark.svg">
  <img alt="Jayfraggs banner" src="assets/banner-light.svg" width="100%">
</picture>

Open to internships and open-source collaboration.

## About

I build agent tooling and applied-ML tools end to end.

## Featured projects

<!-- CATALOG:START -->
<!-- CATALOG:END -->
<!-- STATS:START -->
<!-- STATS:END -->
<!-- ACTIVITY:START -->
<!-- ACTIVITY:END -->
<!-- SNAKE:START -->
<!-- SNAKE:END -->
<!-- METRICS:START -->
<!-- METRICS:END -->
"""


class TestCheckReadme(unittest.TestCase):
    def test_valid_readme_passes(self):
        self.assertEqual(check_readme_content(VALID_README), [])

    def test_rejects_over_120_non_generated_lines(self):
        extra = "\n".join([f"Line {i}" for i in range(130)])
        content = VALID_README + "\n" + extra
        errors = check_readme_content(content)
        self.assertTrue(any("120" in e for e in errors))

    def test_ignores_lines_inside_marker_blocks_for_line_cap(self):
        generated = "\n".join([f"- repo-{i}" for i in range(150)])
        content = VALID_README.replace(
            "<!-- CATALOG:START -->\n<!-- CATALOG:END -->",
            f"<!-- CATALOG:START -->\n{generated}\n<!-- CATALOG:END -->",
        )
        self.assertEqual(check_readme_content(content), [])

    def test_rejects_disallowed_image_host(self):
        bad = VALID_README + '\n<img alt="bad" src="https://github-readme-stats.vercel.app/api?username=x">\n'
        errors = check_readme_content(bad)
        self.assertTrue(any("host" in e.lower() for e in errors))

    def test_allows_shields_io_and_own_raw_host(self):
        good = (
            VALID_README
            + '\n![stars](https://img.shields.io/github/stars/Jayfraggs/caliper?style=flat-square)\n'
            + '![snake](https://raw.githubusercontent.com/Jayfraggs/Jayfraggs/output/snake-dark.svg)\n'
        )
        self.assertEqual(check_readme_content(good), [])

    def test_rejects_image_without_alt(self):
        bad_md = VALID_README + "\n![](https://img.shields.io/badge/a-b-3DDC97)\n"
        bad_html = VALID_README + '\n<img src="assets/divider-dark.svg">\n'
        self.assertTrue(any("alt" in e.lower() for e in check_readme_content(bad_md)))
        self.assertTrue(any("alt" in e.lower() for e in check_readme_content(bad_html)))

    def test_rejects_emoji_in_heading(self):
        bad = VALID_README + "\n## 🚀 Projects\n"
        errors = check_readme_content(bad)
        self.assertTrue(any("emoji" in e.lower() for e in errors))

    def test_rejects_marker_mismatch(self):
        bad = VALID_README.replace("<!-- CATALOG:END -->", "")
        errors = check_readme_content(bad)
        self.assertTrue(any("marker" in e.lower() for e in errors))


if __name__ == "__main__":
    unittest.main()
