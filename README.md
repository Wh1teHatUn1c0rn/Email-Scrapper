# Email-Scrapper

[![test](https://github.com/Wh1teHatUn1c0rn/Email-Scrapper/actions/workflows/test.yml/badge.svg)](https://github.com/Wh1teHatUn1c0rn/Email-Scrapper/actions/workflows/test.yml)
[![release](https://img.shields.io/github/v/release/Wh1teHatUn1c0rn/Email-Scrapper)](https://github.com/Wh1teHatUn1c0rn/Email-Scrapper/releases/latest)
[![python](https://img.shields.io/badge/python-3.10%E2%80%933.14-blue)](pyproject.toml)
[![license](https://img.shields.io/github/license/Wh1teHatUn1c0rn/Email-Scrapper)](LICENSE)

An OSINT crawler that maps the email addresses a website exposes, and the page each was found on.
Only crawl sites you are authorized to assess, and respect their terms of use.

![Email-Scrapper crawling a test site: five addresses found across three pages, including two Cloudflare-protected ones](docs/demo.svg)

## Architecture

![Email-Scrapper architecture: in-scope breadth-first crawl, address extraction, filtering and CSV output](docs/architecture.drawio.svg)

The SVG carries its draw.io source, so it opens for editing in [draw.io](https://app.diagrams.net).

## What it does

Finds plain-text addresses, `mailto:` links, and Cloudflare-protected addresses (`data-cfemail` and
`/cdn-cgi/l/email-protection`, decoded) — while filtering out asset names like `logo@2x.png`. It
crawls one site breadth-first (subdomains included), resolves relative links and fetches each page
once, skips binaries, pauses politely between requests with rotating user agents, and on Ctrl+C
still saves what it found.

## Install

```bash
pipx install git+https://github.com/Wh1teHatUn1c0rn/Email-Scrapper.git
```

From a clone: `pip install -r requirements.txt && python3 scrapme.py`. Releases also carry a wheel.

## Usage

```bash
scrapme https://example.com                                  # CSV out: email,found_on
scrapme https://www.example.com/team -d example.com -m 300 -o example_emails.csv
scrapme                                                      # interactive prompts
```

Exit code 0 when addresses were found, 1 when none were.

## Tests & releases

```bash
pip install -r requirements.txt pytest && pytest
```

Tests start a local site that hides addresses where careless crawlers miss them (deep links,
`mailto:` with a subject, both Cloudflare forms, look-alikes) — the crawl must find exactly the five
real addresses, fetch each page once, and skip the fragment, PDF and off-site links. CI runs on
Python 3.10–3.14, Linux and Windows. Release provenance:
`gh attestation verify email_scrapper-*.whl --repo Wh1teHatUn1c0rn/Email-Scrapper`.

## License

MIT, see [LICENSE](LICENSE).
