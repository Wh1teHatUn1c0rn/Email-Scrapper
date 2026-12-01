# Security policy

## Reporting a vulnerability

Please report security issues through
[private vulnerability reporting](https://github.com/Wh1teHatUn1c0rn/Email-Scrapper/security/advisories/new)
rather than a public issue, and allow time for a fix before discussing it in the open.

Include the version (`scrapme --version`), what you ran, and what happened.

## What counts

- A crafted page that makes Email-Scrapper run code, write a file other than its output file, or hang.
- Following a link outside the `--domain` scope.
- TLS certificate verification being switched off. Email-Scrapper never does this.

## What does not

- The test site in `tests/` is a fixture full of addresses on purpose.
- Collecting the addresses a site publishes is what Email-Scrapper is for.

Only use this on systems you own or are authorized to test.

## Supported versions

The latest release is supported. Fixes go to `main` and into the next release; older versions are not patched.
