import json
import threading
from http.server import ThreadingHTTPServer
from urllib.error import HTTPError
from urllib.parse import quote
from urllib.request import urlopen

from docqa.web import Handler


def _server():
    srv = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, f"http://127.0.0.1:{srv.server_port}"


def test_api_answers_with_sources():
    srv, base = _server()
    try:
        d = json.load(urlopen(f"{base}/api/ask?q={quote('What does prompt caching do?')}"))
        assert d["sources"] and "[1]" in d["answer"]
        assert b"docqa" in urlopen(base + "/").read()
    finally:
        srv.shutdown()


def test_api_rejects_empty_question():
    srv, base = _server()
    try:
        try:
            urlopen(base + "/api/ask?q=")
            assert False, "expected 400"
        except HTTPError as e:
            assert e.code == 400
    finally:
        srv.shutdown()
