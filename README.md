# Email-Scrapper

An OSINT crawler that maps the email addresses a website exposes, and the page each one was found on.

Only crawl sites you are authorized to assess, and respect their terms of use.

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
git clone https://github.com/Wh1teHatUn1c0rn/Email-Scrapper.git
cd Email-Scrapper
pip install -r requirements.txt
```

## Usage

```bash
# crawl a site, results in scraped_emails.txt (CSV: email,found_on)
python3 scrapme.py https://example.com

# stay on one domain, crawl up to 300 pages, faster pauses, custom output file
python3 scrapme.py https://www.example.com/team -d example.com -m 300 --delay 0.5-1 -o example_emails.csv

# interactive: asks for the URL and the domain
python3 scrapme.py
```

The exit code is 0 when addresses were found and 1 when none were.

## License

MIT, see [LICENSE](LICENSE).
