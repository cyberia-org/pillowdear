import base64
import functools
import http.server
import json
import os
import shutil
import socket
import struct
import subprocess
import tempfile
import threading
import time
import unittest
import urllib.request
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


class SilentHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass


class MinimalCDPClient:
    """Minimal RFC 6455 WebSocket client for Headless Chromium CDP using stdlib only."""

    def __init__(self, ws_url: str, timeout: float = 15.0):
        without_scheme = ws_url.split("ws://", 1)[1]
        host_port, path = without_scheme.split("/", 1)
        host, port_str = host_port.split(":", 1)
        self.sock = socket.create_connection((host, int(port_str)), timeout=timeout)
        self.sock.settimeout(timeout)
        key = base64.b64encode(os.urandom(16)).decode("ascii")
        handshake = (
            f"GET /{path} HTTP/1.1\r\n"
            f"Host: {host_port}\r\n"
            "Upgrade: websocket\r\n"
            "Connection: Upgrade\r\n"
            f"Sec-WebSocket-Key: {key}\r\n"
            "Sec-WebSocket-Version: 13\r\n\r\n"
        )
        self.sock.sendall(handshake.encode("ascii"))
        resp = b""
        while b"\r\n\r\n" not in resp:
            chunk = self.sock.recv(4096)
            if not chunk:
                raise RuntimeError("WebSocket handshake closed prematurely")
            resp += chunk
        if not resp.startswith(b"HTTP/1.1 101 "):
            self.sock.close()
            raise RuntimeError(f"WebSocket handshake failed: {resp!r}")
        self._buf = resp.split(b"\r\n\r\n", 1)[1]
        self._msg_id = 0
        self.events = []

    def _recv_exact(self, n: int) -> bytes:
        while len(self._buf) < n:
            chunk = self.sock.recv(65536)
            if not chunk:
                raise EOFError("WebSocket closed")
            self._buf += chunk
        out = self._buf[:n]
        self._buf = self._buf[n:]
        return out

    def _send_text(self, payload: str):
        data = payload.encode("utf-8")
        mask = os.urandom(4)
        header = bytearray([0x81])
        length = len(data)
        if length < 126:
            header.append(0x80 | length)
        elif length < 65536:
            header.append(0x80 | 126)
            header.extend(struct.pack("!H", length))
        else:
            header.append(0x80 | 127)
            header.extend(struct.pack("!Q", length))
        header.extend(mask)
        masked = bytes(b ^ mask[i % 4] for i, b in enumerate(data))
        self.sock.sendall(bytes(header) + masked)

    def _recv_frame(self) -> dict:
        while True:
            b1, b2 = self._recv_exact(2)
            opcode = b1 & 0x0F
            masked = bool(b2 & 0x80)
            length = b2 & 0x7F
            if length == 126:
                length = struct.unpack("!H", self._recv_exact(2))[0]
            elif length == 127:
                length = struct.unpack("!Q", self._recv_exact(8))[0]
            mask = self._recv_exact(4) if masked else b""
            payload = self._recv_exact(length)
            if masked:
                payload = bytes(b ^ mask[i % 4] for i, b in enumerate(payload))
            if opcode == 0x8:
                raise EOFError("WebSocket close frame")
            if opcode == 0x9:
                continue
            if opcode == 0x1:
                return json.loads(payload.decode("utf-8"))

    def send(self, method: str, params: dict | None = None) -> dict:
        self._msg_id += 1
        req_id = self._msg_id
        msg = {"id": req_id, "method": method}
        if params:
            msg["params"] = params
        self._send_text(json.dumps(msg))
        while True:
            frame = self._recv_frame()
            if frame.get("id") == req_id:
                if "error" in frame:
                    raise RuntimeError(f"CDP error on {method}: {frame['error']}")
                return frame.get("result", {})
            self.events.append(frame)

    def eval_js(self, expression: str):
        res = self.send("Runtime.evaluate", {"expression": expression, "returnByValue": True})
        if "exceptionDetails" in res:
            raise AssertionError(f"JS evaluation exception: {res['exceptionDetails']}")
        return res.get("result", {}).get("value")

    def wait_for(self, js_predicate: str, timeout: float = 6.0):
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            val = self.eval_js(js_predicate)
            if val:
                return val
            time.sleep(0.1)
        raise AssertionError(f"Timed out waiting for predicate: {js_predicate}")

    def close(self):
        try:
            self.sock.close()
        except OSError:
            pass


def find_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


class TestSprint4A11yAndHeadlessChromium(unittest.TestCase):
    def test_accessibility_csp_and_external_link_security(self):
        index_tags = parse_tags(ROOT / "index.html")
        skip_links = [a for t, a in index_tags if t == "a" and a.get("href") == "#main-content"]
        self.assertGreaterEqual(len(skip_links), 1)

        csp_metas = [
            a.get("content", "")
            for t, a in index_tags
            if t == "meta" and a.get("http-equiv", "").lower() == "content-security-policy"
        ]
        self.assertEqual(len(csp_metas), 1)
        self.assertIn("default-src 'self'", csp_metas[0])
        self.assertIn("script-src 'self'", csp_metas[0])
        self.assertIn("style-src 'self'", csp_metas[0])
        self.assertIn("img-src 'self' data:", csp_metas[0])

        nav_tabs = [a for t, a in index_tags if t == "button" and a.get("id", "").startswith("nav-")]
        self.assertEqual(len(nav_tabs), 7)
        for tab in nav_tabs:
            self.assertEqual(tab.get("role"), "tab")
            self.assertEqual(tab.get("aria-controls"), "portfolio-stage")

        for html_file in [ROOT / "index.html", *sorted((ROOT / "partials").glob("*.html"))]:
            for tag, attrs in parse_tags(html_file):
                if tag == "a" and attrs.get("target") == "_blank":
                    rel_tokens = set(attrs.get("rel", "").split())
                    self.assertTrue({"noopener", "noreferrer"}.issubset(rel_tokens))

    def test_headless_chromium_e2e_htmx_styles_and_zero_cdn_requests(self):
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

        user_data_dir = tempfile.mkdtemp(prefix="pillowdear-chrome-")
        stderr_log = Path(user_data_dir) / "chrome-stderr.log"
        stderr_fh = stderr_log.open("wb")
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
            stderr=stderr_fh,
        )

        cdp = None
        try:
            for route in (
                "/index.html",
                "/assets/css/tailwind.css",
                "/assets/css/custom.css",
                "/assets/img/pillowdear-profile.jpg",
                "/vendor/htmx/htmx.min.js",
                "/partials/overview.html",
                "/partials/videos-hub.html",
                "/partials/videos-asmr.html",
                "/partials/art-models.html",
                "/partials/press-kit.html",
            ):
                with urllib.request.urlopen(f"http://127.0.0.1:{http_port}{route}", timeout=5) as r:
                    self.assertEqual(r.status, 200)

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
            self.assertIsNotNone(ws_url, "Failed to connect to Headless Chromium CDP")

            cdp = MinimalCDPClient(ws_url)
            cdp.send("Page.enable")
            cdp.send("Runtime.enable")
            cdp.send("Network.enable")

            cdp.send("Page.navigate", {"url": f"http://127.0.0.1:{http_port}/index.html"})
            cdp.wait_for("document.readyState === 'complete' && typeof window.htmx === 'object'")

            self.assertEqual(cdp.eval_js("window.htmx.version"), "2.0.11")
            self.assertEqual(cdp.eval_js("getComputedStyle(document.body).backgroundColor"), "rgb(13, 11, 26)")
            self.assertEqual(cdp.eval_js("getComputedStyle(document.querySelector('header dl')).display"), "grid")

            cdp.eval_js("document.getElementById('nav-videos').click()")
            cdp.wait_for("document.querySelector('#portfolio-stage [data-view=\"videos-hub\"]') !== null")

            cdp.eval_js("document.getElementById('filter-asmr').click()")
            cdp.wait_for("document.querySelector('#video-grid-stage [data-filter=\"asmr\"]') !== null")
            asmr_text = cdp.eval_js("document.getElementById('video-grid-stage').innerText")
            self.assertIn("Dream Entity Sleep Induction", asmr_text)

            cdp.eval_js("document.getElementById('nav-art').click()")
            cdp.wait_for("document.querySelector('#portfolio-stage [data-view=\"art-models\"]') !== null")

            cdp.eval_js("document.getElementById('nav-press').click()")
            cdp.wait_for("document.querySelector('#portfolio-stage [data-view=\"press-kit\"]') !== null")

            exceptions = [e for e in cdp.events if e.get("method") == "Runtime.exceptionThrown"]
            self.assertEqual(exceptions, [])

            external_requests = []
            for ev in cdp.events:
                if ev.get("method") == "Network.requestWillBeSent":
                    url = ev.get("params", {}).get("request", {}).get("url", "")
                    if url.startswith(("http://", "https://")) and not url.startswith(f"http://127.0.0.1:{http_port}"):
                        external_requests.append(url)
            self.assertEqual(external_requests, [])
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
            stderr_fh.close()
            shutil.rmtree(user_data_dir, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
