# Email-Scrapper

[![test](https://github.com/Wh1teHatUn1c0rn/Email-Scrapper/actions/workflows/test.yml/badge.svg)](https://github.com/Wh1teHatUn1c0rn/Email-Scrapper/actions/workflows/test.yml)
[![release](https://img.shields.io/github/v/release/Wh1teHatUn1c0rn/Email-Scrapper)](https://github.com/Wh1teHatUn1c0rn/Email-Scrapper/releases/latest)
[![python](https://img.shields.io/badge/python-3.10%E2%80%933.14-blue)](pyproject.toml)
[![license](https://img.shields.io/github/license/Wh1teHatUn1c0rn/Email-Scrapper)](LICENSE)

An OSINT crawler that maps the email addresses a website exposes, and the page each one was found on.

Only crawl sites you are authorized to assess, and respect their terms of use.

![Email-Scrapper crawling a test site: five addresses found across three pages, including two Cloudflare-protected ones](docs/demo.svg)

## What it finds

- **Plain-text addresses** anywhere in a page.
- **`mailto:` links**, including ones with a `?subject=`.
- **Cloudflare-protected addresses** (`data-cfemail` and `/cdn-cgi/l/email-protection#…`), decoded.

Image and asset names that look like addresses, such as `logo@2x.png`, are filtered out.

## How it crawls

- **Scope:** breadth-first over one site, subdomains included. Use `-d` to set the domain.
- **Links:** relative links are resolved against the page they appear on, and `#fragments` are ignored, so no page is fetched twice.
- **Skipped files:** images, PDFs, archives and other binary links are not downloaded.
- **Politeness:** a random pause between requests (1 to 3 seconds by default), with rotating browser user agents.
- **Interrupting:** Ctrl+C stops the crawl and still saves what was found.

## Install

```bash
pipx install git+https://github.com/Wh1teHatUn1c0rn/Email-Scrapper.git     # puts `scrapme` on your PATH
```

From a clone instead: `pip install -r requirements.txt`, then `python3 scrapme.py`. Each [release](https://github.com/Wh1teHatUn1c0rn/Email-Scrapper/releases) also carries a wheel.

## Usage

```bash
# crawl a site, results in scraped_emails.txt (CSV: email,found_on)
scrapme https://example.com

# stay on one domain, crawl up to 300 pages, faster pauses, custom output file
scrapme https://www.example.com/team -d example.com -m 300 --delay 0.5-1 -o example_emails.csv

# interactive: asks for the URL and the domain
scrapme
```

The exit code is 0 when addresses were found and 1 when none were.

## Tests

```bash
pip install -r requirements.txt pytest
pytest
```

The tests start a small local site that hides addresses in the places a careless crawler misses:
- two links deep behind a relative link
- in a `mailto:` link with a subject
- behind both forms of Cloudflare protection
- next to look-alikes such as `logo@2x.png`

The crawl must find exactly the five real addresses and fetch each page once. It must skip the fragment link, the PDF and the off-site link. Unit tests cover address cleaning, Cloudflare decoding and scope rules. Command-line tests cover the CSV output, the interactive prompts and the exit codes.

GitHub Actions runs the suite on Python 3.10 to 3.14 on Linux, plus Windows, and checks that the built package installs and runs.

## Verifying a download

Release files are built by GitHub Actions, which signs a record of how each one was built.
To check that a file you downloaded came from this repository's CI, use the GitHub CLI:

```bash
gh attestation verify email_scrapper-2.0.0-py3-none-any.whl --repo Wh1teHatUn1c0rn/Email-Scrapper
```

## License

MIT, see [LICENSE](LICENSE).
