import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

import pytest

BODY = b'{"rows": [1, 2, 3]}\n'


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, format, *args):  # keep test output quiet
        pass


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
