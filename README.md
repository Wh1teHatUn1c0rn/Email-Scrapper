# Email-Scrapper

Crawls a website and lists the email addresses it exposes, with the page each one was found on.
Only crawl sites you have permission to assess, and follow their terms of use.

![Email-Scrapper crawling a test site: five addresses on three pages](docs/demo.svg)

## Install

```bash
pipx install git+https://github.com/Wh1teHatUn1c0rn/Email-Scrapper.git
```

Or from a clone: `pip install -r requirements.txt && python3 scrapme.py`.

## Usage

```bash
scrapme https://example.com                                  # CSV out: email, found_on
scrapme https://www.example.com/team -d example.com -m 300 -o example_emails.csv
scrapme                                                      # asks for the details
```

Exit code 0 when it finds addresses, 1 when it finds none.

## What it finds

Plain-text addresses, `mailto:` links, and addresses hidden by Cloudflare's email protection, which
it decodes. File names that look like addresses, such as `logo@2x.png`, are ignored. It stays on one
site (subdomains included), fetches each page once, skips binary files, waits between requests, and
saves what it has found if you press Ctrl+C.

![Email-Scrapper architecture](docs/architecture.drawio.svg)

## Tests

```bash
pip install -r requirements.txt pytest && pytest
```

## License

MIT, see [LICENSE](LICENSE).
