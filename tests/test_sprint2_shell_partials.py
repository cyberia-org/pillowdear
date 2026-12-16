import re
import unittest
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class TagCollector(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tags = []

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))


def parse_tags(path: Path):
    parser = TagCollector()
    parser.feed(path.read_text(encoding="utf-8"))
    return parser.tags


class TestSprint2ShellAndCorePartials(unittest.TestCase):
    def test_index_loads_direct_local_assets_with_zero_active_cdns(self):
        index_path = ROOT / "index.html"
        tags = parse_tags(index_path)

        stylesheets = [a for t, a in tags if t == "link" and a.get("rel") == "stylesheet"]
        scripts = [a for t, a in tags if t == "script" and a.get("src")]

        hrefs = [s.get("href", "") for s in stylesheets]
        srcs = [s.get("src", "") for s in scripts]

        self.assertIn("./assets/css/tailwind.css", hrefs)
        self.assertIn("./assets/css/custom.css", hrefs)
        self.assertIn("./vendor/htmx/htmx.min.js", srcs)

        for url in hrefs + srcs:
            self.assertFalse(url.startswith(("http://", "https://", "//")))

        tw_link = next(s for s in stylesheets if s.get("href") == "./assets/css/tailwind.css")
        htmx_script = next(s for s in scripts if s.get("src") == "./vendor/htmx/htmx.min.js")
        self.assertTrue(tw_link.get("data-cdn-backup", "").startswith("https://"))
        self.assertTrue(htmx_script.get("data-cdn-backup", "").startswith("https://"))

    def test_index_semantic_shell_hero_and_htmx_stage(self):
        index_path = ROOT / "index.html"
        html = index_path.read_text(encoding="utf-8")
        tags = parse_tags(index_path)
        tag_names = {t for t, _ in tags}

        for landmark in ("header", "nav", "main", "footer"):
            self.assertIn(landmark, tag_names)

        self.assertIn("https://youtube.com/@pillowdear", html)
        self.assertEqual(len([a for _, a in tags if a.get("id") == "portfolio-stage"]), 1)
        self.assertEqual(len([a for _, a in tags if a.get("id") == "stage-loader"]), 1)

    def test_core_partials_exist_and_match_htmx_nav(self):
        tags = parse_tags(ROOT / "index.html")
        hx_gets = [a["hx-get"] for _, a in tags if "hx-get" in a]
        for required in ("./partials/overview.html", "./partials/about.html", "./partials/milestones.html"):
            self.assertIn(required, hx_gets)
            self.assertTrue((ROOT / required.lstrip("./")).is_file())

        about_text = (ROOT / "partials" / "about.html").read_text(encoding="utf-8")
        self.assertIn("PillowDear", about_text)
        self.assertIn("ASMR", about_text)

    def test_tailwind_compiled_utilities_from_markup(self):
        css = (ROOT / "assets" / "css" / "tailwind.css").read_text(encoding="utf-8")
        for utility in (".flex", ".grid", ".rounded-2xl", ".mx-auto", ".object-cover"):
            self.assertRegex(css, re.escape(utility) + r"[\s,{:]")


if __name__ == "__main__":
    unittest.main()
