import os
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import scrapme  # noqa: E402


def cf_encode(email, key=0x42):
    return f"{key:02x}" + "".join(f"{ord(c) ^ key:02x}" for c in email)


# A small site: addresses hide two links deep, behind Cloudflare protection, and next to look-alikes.
PAGES = {
    "/": '<a href="sub/page1.html">one</a> <a href="mailto:top@example.test?subject=hi">mail</a> '
         '<a href="https://elsewhere.test/x">off-site</a> <img src="/img/logo@2x.png"> front@example.test',
    "/sub/page1.html": f'<a href="page2.html">two</a> <a href="#top">top</a> <a href="brochure.pdf">pdf</a> '
                       f'<a href="/cdn-cgi/l/email-protection#{cf_encode("cf@example.test")}">mail</a> '
                       f'<span class="__cf_email__" data-cfemail="{cf_encode("span@example.test")}">[email protected]</span>',
    "/sub/page2.html": "Deep page: Deep@Example.test. Also icon@3x.png and sprite@2x.webp",
    "/sub/brochure.pdf": "pdf-only@example.test",
}


class Site(BaseHTTPRequestHandler):
    hits = []

    def log_message(self, *args):
        pass

    def do_GET(self):
        Site.hits.append(self.path)
        body = PAGES.get(self.path.split("?")[0])
        ctype = "application/pdf" if self.path.endswith(".pdf") else "text/html"
        data = (body or "not found").encode()
        self.send_response(200 if body else 404)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


@pytest.fixture(scope="module")
def site():
    server = ThreadingHTTPServer(("127.0.0.1", 0), Site)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_address[1]}"
    server.shutdown()


# ---------------------------------------------------------------- unit

@pytest.mark.parametrize("raw,expected", [
    ("Someone@Example.COM", "someone@example.com"),
    ("logo@2x.png", None),
    ("bundle@1.0.0.js", None),
    ("a%40b@example.test", None),
    ("first.last+tag@sub.example.co.uk.", "first.last+tag@sub.example.co.uk"),
])
def test_clean_email(raw, expected):
    assert scrapme.clean_email(raw) == expected


def test_decode_cloudflare():
    assert scrapme.decode_cloudflare(cf_encode("hidden@example.test")) == "hidden@example.test"
    assert scrapme.decode_cloudflare("zz") is None


def test_scope_includes_subdomains_but_not_lookalikes():
    assert scrapme.in_scope("https://blog.example.test/x", "example.test")
    assert scrapme.in_scope("https://example.test/", "example.test")
    assert not scrapme.in_scope("https://notexample.test/", "example.test")
    assert not scrapme.in_scope("https://example.test.evil.com/", "example.test")


# ---------------------------------------------------------------- crawl

def test_crawl_finds_every_planted_address(site):
    Site.hits.clear()
    found = scrapme.scrape_emails(f"{site}/", max_pages=20, delay=(0, 0))
    assert set(found) == {"front@example.test", "top@example.test", "cf@example.test",
                          "span@example.test", "deep@example.test"}
    assert found["deep@example.test"].endswith("/sub/page2.html")     # relative link resolved from /sub/


def test_crawl_skips_fragments_files_and_other_sites(site):
    Site.hits.clear()
    scrapme.scrape_emails(f"{site}/", max_pages=20, delay=(0, 0))
    assert sorted(Site.hits) == ["/", "/sub/page1.html", "/sub/page2.html"]     # each page once, no PDF


def test_cli_writes_csv(site, tmp_path):
    out = tmp_path / "emails.csv"
    assert scrapme.main([f"{site}/", "--delay", "0", "-o", str(out)]) == 0
    lines = out.read_text().splitlines()
    assert lines[0] == "email,found_on" and len(lines) == 6


def test_interactive_mode(site, tmp_path, monkeypatch):
    answers = iter([f"{site}/sub/page2.html", ""])
    monkeypatch.setattr("builtins.input", lambda prompt="": next(answers))
    out = tmp_path / "emails.csv"
    assert scrapme.main(["--delay", "0", "-o", str(out)]) == 0
    assert "deep@example.test" in out.read_text()


def test_no_addresses_exits_1(site, tmp_path):
    assert scrapme.main([f"{site}/missing", "--delay", "0", "-o", str(tmp_path / "x.csv")]) == 1
