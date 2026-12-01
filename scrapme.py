#!/usr/bin/env python3
"""Email-Scrapper: an OSINT crawler that maps the email addresses a website exposes.

It crawls one site breadth-first, reads plain-text addresses, mailto: links and
Cloudflare-protected addresses, and records the page each address was found on.

Only crawl sites you are authorized to assess, and respect their terms of use.
"""
import argparse
import random
import re
import sys
import time
from collections import deque
from urllib.parse import unquote, urldefrag, urljoin, urlparse

import requests
from bs4 import BeautifulSoup

__version__ = "2.0.0"

USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_4) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.4 Safari/605.1.15",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:125.0) Gecko/20100101 Firefox/125.0",
]

EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,24}")
# "logo@2x.png" looks like an address; real top-level domains are never file extensions
FILE_SUFFIXES = {
    "png", "jpg", "jpeg", "gif", "svg", "webp", "avif", "ico", "bmp", "tif", "tiff",
    "css", "js", "map", "json", "woff", "woff2", "ttf", "eot", "otf", "mp4", "webm", "mp3",
}
SKIP_LINK_SUFFIXES = (
    ".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp", ".ico", ".pdf", ".zip", ".gz", ".rar",
    ".7z", ".mp4", ".mp3", ".webm", ".avi", ".mov", ".exe", ".dmg", ".iso", ".woff", ".woff2",
    ".ttf", ".css", ".js", ".xml", ".rss",
)


def clean_email(raw):
    email = unquote(raw).strip().strip(".").lower()
    if not EMAIL_RE.fullmatch(email):
        return None
    if email.rsplit(".", 1)[-1] in FILE_SUFFIXES:
        return None
    return email


def decode_cloudflare(hex_string):
    """Cloudflare email protection: first byte is the XOR key for the rest."""
    try:
        data = bytes.fromhex(hex_string)
        return "".join(chr(b ^ data[0]) for b in data[1:])
    except (ValueError, IndexError):
        return None


def in_scope(url, domain):
    host = (urlparse(url).hostname or "").lower()
    return host == domain or host.endswith("." + domain)


def extract(page_url, html_text, is_html):
    """Return (emails, links) found in one response."""
    emails = {e for e in (clean_email(m) for m in EMAIL_RE.findall(html_text)) if e}
    links = []
    if not is_html:
        return emails, links
    soup = BeautifulSoup(html_text, "html.parser")
    for tag in soup.find_all(attrs={"data-cfemail": True}):
        decoded = decode_cloudflare(tag["data-cfemail"])
        if decoded and clean_email(decoded):
            emails.add(clean_email(decoded))
    for a in soup.find_all("a", href=True):
        href = a["href"].strip()
        if href.lower().startswith("mailto:"):
            address = clean_email(href[7:].split("?", 1)[0])
            if address:
                emails.add(address)
            continue
        if "/cdn-cgi/l/email-protection#" in href:
            decoded = decode_cloudflare(href.split("#", 1)[1])
            if decoded and clean_email(decoded):
                emails.add(clean_email(decoded))
            continue
        link = urldefrag(urljoin(page_url, href))[0]      # relative to THIS page, fragment removed
        if urlparse(link).scheme in ("http", "https") and not urlparse(link).path.lower().endswith(SKIP_LINK_SUFFIXES):
            links.append(link)
    return emails, links


def scrape_emails(start_url, domain=None, max_pages=100, delay=(1.0, 3.0), timeout=10):
    domain = (domain or urlparse(start_url).hostname or "").lower()
    if domain.startswith("www."):
        domain = domain[4:]
    queue, seen = deque([urldefrag(start_url)[0]]), {urldefrag(start_url)[0]}
    found = {}          # email -> first page it was seen on
    pages = 0
    session = requests.Session()

    try:
        while queue and pages < max_pages:
            url = queue.popleft()
            pages += 1
            print(f"[{pages}] {url}")
            try:
                resp = session.get(url, headers={"User-Agent": random.choice(USER_AGENTS)}, timeout=timeout)
            except requests.RequestException as e:
                print(f"    [!] {e.__class__.__name__}")
                continue
            ctype = resp.headers.get("Content-Type", "")
            if not ("html" in ctype or ctype.startswith("text/")):
                continue
            emails, links = extract(resp.url, resp.text, "html" in ctype)
            for email in sorted(emails):
                if email not in found:
                    found[email] = resp.url
                    print(f"    [+] {email}")
            for link in links:
                if link not in seen and in_scope(link, domain):
                    seen.add(link)
                    queue.append(link)
            if queue and delay[1] > 0:
                time.sleep(random.uniform(*delay))
    except KeyboardInterrupt:
        print("[-] Interrupted, saving what was found so far.")

    print(f"[*] {pages} page(s) crawled, {len(found)} address(es) found.")
    return found


def main(argv=None):
    parser = argparse.ArgumentParser(prog="scrapme", description="Map the email addresses a website exposes. "
                                                 "Only crawl sites you are authorized to assess.")
    parser.add_argument("--version", action="version", version=f"Email-Scrapper {__version__}")
    parser.add_argument("url", nargs="?", help="start URL, e.g. https://example.com (asked for if left out)")
    parser.add_argument("-d", "--domain", help="domain to stay on, subdomains included (default: the start URL's domain)")
    parser.add_argument("-m", "--max-pages", type=int, default=100, help="maximum pages to crawl (default 100)")
    parser.add_argument("--delay", default="1-3", help="random pause between requests in seconds, e.g. 1-3 or 0 (default 1-3)")
    parser.add_argument("-o", "--output", default="scraped_emails.txt", help="output file (default scraped_emails.txt)")
    args = parser.parse_args(argv)

    url = args.url or input("[+] Enter target URL to scan: ").strip()
    domain = args.domain
    if not args.url and not domain:
        domain = input("[+] Enter domain to restrict crawling (optional): ").strip() or None
    if not urlparse(url).scheme:
        url = "https://" + url
    lo, _, hi = args.delay.partition("-")
    delay = (float(lo), float(hi or lo))

    found = scrape_emails(url, domain, args.max_pages, delay)
    if not found:
        print("[-] No emails found.")
        return 1
    with open(args.output, "w", encoding="utf-8") as fh:
        fh.write("email,found_on\n")
        for email in sorted(found):
            fh.write(f"{email},{found[email]}\n")
    print(f"[*] Saved to {args.output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
