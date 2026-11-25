import gzip
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

import pytest

from landscape.fetch import http

BODY = b'{"rows": [1, 2, 3]}\n'


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, format, *args):  # keep test output quiet
        pass

    def do_GET(self):
        if self.path == "/gzipped.json":  # compressed although we never asked
            body = gzip.compress(BODY)
            self.send_response(200)
            self.send_header("Content-Encoding", "gzip")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        super().do_GET()


@pytest.fixture
def server(tmp_path):
    """A local HTTP server serving board.json: a dummy source, no network needed."""
    site = tmp_path / "site"
    site.mkdir()
    (site / "board.json").write_bytes(BODY)
    httpd = ThreadingHTTPServer(
        ("127.0.0.1", 0), partial(QuietHandler, directory=str(site))
    )
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{httpd.server_port}"
    httpd.shutdown()


@pytest.fixture(autouse=True)
def fast_polite_fetching(monkeypatch):
    """No 2 s waits in tests, and a fresh robots.txt cache per test."""
    monkeypatch.setattr(http, "MIN_DELAY", 0)
    monkeypatch.setattr(http, "_robots", {})
    monkeypatch.setattr(http, "_last_request", {})
