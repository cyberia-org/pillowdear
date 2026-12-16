import functools
import hashlib
import http.server
import json
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import unittest
import urllib.request
from pathlib import Path

TESTS_DIR = Path(__file__).resolve().parent
if str(TESTS_DIR) not in sys.path:
    sys.path.insert(0, str(TESTS_DIR))

from test_sprint4_a11y_chromium import (
    MinimalCDPClient,
    ROOT,
    SilentHandler,
    find_free_port,
    parse_tags,
)


def parse_jpeg_dimensions(data: bytes) -> tuple[int, int]:
    """Parse width and height from a JPEG binary buffer using stdlib only."""
    if len(data) < 4 or data[:3] != b"\xff\xd8\xff":
        raise AssertionError("Invalid JPEG SOI header")
    i = 2
    n = len(data)
    while i < n:
        while i < n and data[i] == 0xFF:
            i += 1
        if i >= n:
            break
        marker = data[i]
        i += 1
        if marker in (0xD8, 0xD9) or 0xD0 <= marker <= 0xD7 or marker == 0x01:
            continue
        if i + 2 > n:
            break
        seg_len = int.from_bytes(data[i : i + 2], "big")
        if marker in (0xC0, 0xC1, 0xC2):
            if i + 7 > n:
                break
            height = int.from_bytes(data[i + 3 : i + 5], "big")
            width = int.from_bytes(data[i + 5 : i + 7], "big")
            return width, height
        i += seg_len
    raise AssertionError("Could not find JPEG SOF frame dimensions")


class TestSprint5ProfilePictureAndLocalBuild(unittest.TestCase):
    def test_profile_picture_asset_binary_dimensions_and_checksum(self):
        img_path = ROOT / "assets" / "img" / "pillowdear-profile.jpg"
        self.assertTrue(img_path.is_file())
        data = img_path.read_bytes()
        self.assertGreater(len(data), 10_000)
        self.assertEqual(data[:3], b"\xff\xd8\xff")
        self.assertEqual(data[-2:], b"\xff\xd9")

        width, height = parse_jpeg_dimensions(data)
        self.assertEqual((width, height), (900, 900))

        actual_sha = hashlib.sha256(data).hexdigest()
        packages = json.loads((ROOT / "vendor" / "packages.json").read_text(encoding="utf-8"))
        self.assertEqual(packages["assets"]["pillowdear-profile"]["sha256"], actual_sha)
        backups = json.loads((ROOT / "vendor" / "cdn-backups.json").read_text(encoding="utf-8"))
        self.assertEqual(backups["backups"]["pillowdear-profile"]["sha256"], actual_sha)

    def test_index_profile_picture_markup_and_css_isolation(self):
        index_path = ROOT / "index.html"
        tags = parse_tags(index_path)
        imgs = [a for t, a in tags if t == "img" and a.get("id") == "creator-profile-picture"]
        self.assertEqual(len(imgs), 1)
        pfp = imgs[0]
        self.assertEqual(pfp.get("src"), "./assets/img/pillowdear-profile.jpg")
        self.assertIn("PillowDear", pfp.get("alt", ""))
        self.assertEqual(pfp.get("width"), "96")
        self.assertEqual(pfp.get("height"), "96")
        self.assertTrue(pfp.get("data-cdn-backup", "").startswith("https://"))

        custom_css = (ROOT / "assets" / "css" / "custom.css").read_text(encoding="utf-8")
        self.assertIn(".aurora-avatar::before", custom_css)
        avatar_rule = re.search(r"\.aurora-avatar\s*\{([^}]*)\}", custom_css)
        self.assertIsNotNone(avatar_rule)
        self.assertNotIn("animation: aurora-drift", avatar_rule.group(1))

    def test_headless_chromium_profile_picture_pixels_and_viewports(self):
        chromium = (
            shutil.which("google-chrome")
            or shutil.which("google-chrome-stable")
            or shutil.which("chromium")
            or shutil.which("chromium-browser")
        )
        self.assertIsNotNone(chromium)

        http_port = find_free_port()
        cdp_port = find_free_port()
        httpd = http.server.ThreadingHTTPServer(
            ("127.0.0.1", http_port), functools.partial(SilentHandler, directory=str(ROOT))
        )
        threading.Thread(target=httpd.serve_forever, daemon=True).start()

        user_data_dir = tempfile.mkdtemp(prefix="pillowdear-pfp-")
        chrome_proc = subprocess.Popen(
            [
                chromium,
                "--headless=new",
                "--no-sandbox",
                "--disable-gpu",
                "--disable-dev-shm-usage",
                "--no-first-run",
                "--no-default-browser-check",
                "--remote-debugging-address=127.0.0.1",
                f"--remote-debugging-port={cdp_port}",
                "--remote-allow-origins=*",
                f"--user-data-dir={user_data_dir}",
                "about:blank",
            ],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )

        cdp = None
        try:
            ws_url = None
            deadline = time.monotonic() + 15.0
            while time.monotonic() < deadline:
                try:
                    with urllib.request.urlopen(f"http://127.0.0.1:{cdp_port}/json", timeout=2) as r:
                        targets = json.loads(r.read().decode("utf-8"))
                        page = next((t for t in targets if t.get("type") == "page"), None)
                        if page and page.get("webSocketDebuggerUrl"):
                            ws_url = page["webSocketDebuggerUrl"]
                            break
                except Exception:
                    time.sleep(0.2)
            self.assertIsNotNone(ws_url)

            cdp = MinimalCDPClient(ws_url)
            cdp.send("Page.enable")
            cdp.send("Runtime.enable")
            cdp.send("Network.enable")
            cdp.send(
                "Emulation.setDeviceMetricsOverride",
                {"width": 1280, "height": 900, "deviceScaleFactor": 1, "mobile": False},
            )
            cdp.send("Page.navigate", {"url": f"http://127.0.0.1:{http_port}/index.html"})
            cdp.wait_for(
                "document.readyState === 'complete' && document.getElementById('creator-profile-picture')?.complete === true"
            )

            pfp_state = cdp.eval_js(
                """(() => {
                    const img = document.getElementById('creator-profile-picture');
                    const cs = getComputedStyle(img);
                    const pcs = getComputedStyle(img.parentElement);
                    const rect = img.getBoundingClientRect();
                    return {
                        complete: img.complete,
                        naturalWidth: img.naturalWidth,
                        naturalHeight: img.naturalHeight,
                        objectFit: cs.objectFit,
                        filter: cs.filter,
                        parentFilter: pcs.filter,
                        width: rect.width,
                        height: rect.height
                    };
                })()"""
            )
            self.assertTrue(pfp_state["complete"])
            self.assertEqual(pfp_state["naturalWidth"], 900)
            self.assertEqual(pfp_state["naturalHeight"], 900)
            self.assertEqual(pfp_state["objectFit"], "cover")
            self.assertEqual(pfp_state["filter"], "none")
            self.assertEqual(pfp_state["parentFilter"], "none")
            self.assertGreaterEqual(pfp_state["width"], 90.0)
            self.assertLessEqual(abs(pfp_state["width"] - pfp_state["height"]), 1.0)

            pixel_stats = cdp.eval_js(
                """(() => {
                    const img = document.getElementById('creator-profile-picture');
                    const c = document.createElement('canvas');
                    c.width = 64; c.height = 64;
                    const ctx = c.getContext('2d');
                    ctx.drawImage(img, 0, 0, 64, 64);
                    const d = ctx.getImageData(0, 0, 64, 64).data;
                    let minAlpha = 255, rMin = 255, rMax = 0, gMin = 255, gMax = 0, bMin = 255, bMax = 0;
                    for (let i = 0; i < d.length; i += 4) {
                        if (d[i+3] < minAlpha) minAlpha = d[i+3];
                        if (d[i] < rMin) rMin = d[i]; if (d[i] > rMax) rMax = d[i];
                        if (d[i+1] < gMin) gMin = d[i+1]; if (d[i+1] > gMax) gMax = d[i+1];
                        if (d[i+2] < bMin) bMin = d[i+2]; if (d[i+2] > bMax) bMax = d[i+2];
                    }
                    return { minAlpha, rSpan: rMax - rMin, gSpan: gMax - gMin, bSpan: bMax - bMin };
                })()"""
            )
            self.assertGreaterEqual(pixel_stats["minAlpha"], 250)
            self.assertGreater(pixel_stats["rSpan"], 40)
            self.assertGreater(pixel_stats["gSpan"], 40)
            self.assertGreater(pixel_stats["bSpan"], 40)

            cdp.send(
                "Emulation.setDeviceMetricsOverride",
                {"width": 375, "height": 812, "deviceScaleFactor": 2, "mobile": True},
            )
            mobile_state = cdp.eval_js(
                """(() => {
                    const img = document.getElementById('creator-profile-picture');
                    const rect = img.getBoundingClientRect();
                    return { width: rect.width, height: rect.height, scrollWidth: document.documentElement.scrollWidth };
                })()"""
            )
            self.assertGreaterEqual(mobile_state["width"], 76.0)
            self.assertLessEqual(abs(mobile_state["width"] - mobile_state["height"]), 1.0)
            self.assertLessEqual(mobile_state["scrollWidth"], 375)
        finally:
            if cdp is not None:
                cdp.close()
            chrome_proc.terminate()
            try:
                chrome_proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                chrome_proc.kill()
            httpd.shutdown()
            httpd.server_close()
            shutil.rmtree(user_data_dir, ignore_errors=True)

    def test_no_ci_workflows_and_local_build_script(self):
        wf_dir = ROOT / ".github" / "workflows"
        if wf_dir.exists():
            self.assertEqual(list(wf_dir.glob("*.yml")) + list(wf_dir.glob("*.yaml")), [])
        script = (ROOT / "scripts" / "build.sh").read_text(encoding="utf-8")
        for needle in ("tailwindcss", "python3 -m unittest discover -s tests -v", ".nojekyll", "gh-pages", "--publish"):
            self.assertIn(needle, script)

    def test_cocomo_2000_report_exists(self):
        report = (ROOT / "docs" / "developer" / "04-COCOMO-2000-REPORT.md").read_text(encoding="utf-8")
        for needle in ("COCOMO II.2000", "2.94", "0.91", "3.67", "0.28", "AI-Tools", "Device Depreciation"):
            self.assertIn(needle, report)


if __name__ == "__main__":
    unittest.main()
