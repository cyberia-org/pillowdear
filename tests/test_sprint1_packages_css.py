import hashlib
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class TestSprint1PackagesAndCss(unittest.TestCase):
    def test_vendored_htmx_direct_package_and_checksum(self):
        htmx_js = ROOT / "vendor" / "htmx" / "htmx.min.js"
        htmx_license = ROOT / "vendor" / "htmx" / "LICENSE"
        manifest_path = ROOT / "vendor" / "packages.json"

        self.assertTrue(htmx_js.is_file(), "Direct vendor package vendor/htmx/htmx.min.js is missing")
        self.assertTrue(htmx_license.is_file(), "Upstream HTMX LICENSE is missing")
        self.assertTrue(manifest_path.is_file(), "vendor/packages.json manifest is missing")

        content = htmx_js.read_bytes()
        self.assertGreater(len(content), 30_000)
        text = content.decode("utf-8", errors="replace")
        self.assertIn("htmx:beforeSwap", text)
        self.assertIn("hx-trigger", text)

        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        htmx_entry = manifest["packages"]["htmx.org"]
        self.assertEqual(hashlib.sha256(content).hexdigest(), htmx_entry["sha256"])

    def test_backup_cdn_manifest_is_valid_cold_standby(self):
        backup_path = ROOT / "vendor" / "cdn-backups.json"
        self.assertTrue(backup_path.is_file())
        data = json.loads(backup_path.read_text(encoding="utf-8"))
        self.assertEqual(data.get("mode"), "backup-only")
        backups = data.get("backups", {})
        for pkg in ("htmx.org", "tailwindcss"):
            urls = backups[pkg].get("urls", [])
            self.assertGreaterEqual(len(urls), 2)
            for url in urls:
                self.assertTrue(url.startswith("https://"))
        self.assertIn("pillowdear-profile", backups)

    def test_tailwind_source_config_and_compiled_bundle(self):
        self.assertTrue((ROOT / "tailwind.config.js").is_file())
        src_text = (ROOT / "src" / "css" / "input.css").read_text(encoding="utf-8")
        self.assertIn('@import "tailwindcss"', src_text)

        out_text = (ROOT / "assets" / "css" / "tailwind.css").read_text(encoding="utf-8")
        self.assertGreater(len(out_text), 3_000)
        self.assertIn("tailwindcss v4", out_text)
        self.assertIn("@layer base", out_text)

    def test_css3_custom_design_layer(self):
        text = (ROOT / "assets" / "css" / "custom.css").read_text(encoding="utf-8")
        for token in (
            ":root",
            "--bg-void: #0d0b1a",
            "--accent-periwinkle",
            "--accent-peach",
            ".aurora-avatar::before",
            "@keyframes",
            "backdrop-filter",
            ".htmx-indicator",
            "@media (prefers-reduced-motion: reduce)",
            "@media print",
        ):
            self.assertIn(token, text, f"Missing CSS3 feature {token!r}")


if __name__ == "__main__":
    unittest.main()
