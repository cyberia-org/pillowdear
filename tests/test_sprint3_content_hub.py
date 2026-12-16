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


class TestSprint3ContentHub(unittest.TestCase):
    def test_primary_nav_wires_all_sdd_views(self):
        tags = parse_tags(ROOT / "index.html")
        hx_gets = {a["hx-get"] for _, a in tags if "hx-get" in a}
        expected_views = {
            "./partials/overview.html",
            "./partials/videos-hub.html",
            "./partials/art-models.html",
            "./partials/milestones.html",
            "./partials/about.html",
            "./partials/community.html",
            "./partials/press-kit.html",
        }
        self.assertTrue(expected_views.issubset(hx_gets))
        for rel in expected_views:
            self.assertTrue((ROOT / rel.lstrip("./")).is_file())

    def test_videos_hub_nested_htmx_filter_contracts(self):
        hub_path = ROOT / "partials" / "videos-hub.html"
        tags = parse_tags(hub_path)
        stages = [a for _, a in tags if a.get("id") == "video-grid-stage"]
        self.assertEqual(len(stages), 1)
        self.assertEqual(stages[0].get("aria-live"), "polite")

        filter_routes = {
            a["hx-get"]
            for _, a in tags
            if a.get("hx-target") == "#video-grid-stage" and "hx-get" in a
        }
        expected_filters = {
            "./partials/videos-all.html",
            "./partials/videos-asmr.html",
            "./partials/videos-music.html",
            "./partials/videos-gaming.html",
        }
        self.assertEqual(filter_routes, expected_filters)
        for rel in expected_filters:
            self.assertTrue((ROOT / rel.lstrip("./")).is_file())

    def test_all_hx_get_routes_resolve_and_partials_have_zero_cdns(self):
        html_files = [ROOT / "index.html", *sorted((ROOT / "partials").glob("*.html"))]
        for path in html_files:
            for tag, attrs in parse_tags(path):
                if "hx-get" in attrs:
                    self.assertTrue((ROOT / attrs["hx-get"].lstrip("./")).is_file())
                if tag == "script" and attrs.get("src"):
                    self.assertFalse(attrs["src"].startswith(("http://", "https://", "//")))
                if tag == "link" and attrs.get("rel") == "stylesheet":
                    self.assertFalse(attrs.get("href", "").startswith(("http://", "https://", "//")))

    def test_art_community_and_press_kit_domain_content(self):
        art = (ROOT / "partials" / "art-models.html").read_text(encoding="utf-8")
        self.assertIn("Self-Drawn VTuber Models", art)
        self.assertIn("Handcam", art)

        community = (ROOT / "partials" / "community.html").read_text(encoding="utf-8")
        self.assertIn("https://youtube.com/@pillowdear", community)

        press = (ROOT / "partials" / "press-kit.html").read_text(encoding="utf-8")
        self.assertIn("165K+", press)
        self.assertIn("482+", press)


if __name__ == "__main__":
    unittest.main()
