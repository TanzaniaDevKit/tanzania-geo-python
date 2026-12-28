# Security

## Scope

`tanzania-geo` is a data lookup library with no runtime dependencies. It makes
no network requests, reads no files outside its own package, and does no heavy
work at import time.

Worth reporting:

- Input to any public function that causes excessive CPU or memory use.
- A weakness in the build or publish workflow, or in how the embedded dataset is
  verified.
- Any credential committed by mistake.

A wrong place name is a data issue. Report it to the
[data repository](https://github.com/TanzaniaDevKit/tanzania-geo-data/issues/new/choose).

## Reporting

Please do not open a public issue. Use **Security → Report a vulnerability** in
this repository (GitHub private vulnerability reporting). The report is visible
only to the maintainers.

## Supply chain

- The embedded dataset is verified against SHA-256 checksums on every CI run.
- Releases are uploaded from CI with PyPI trusted publishing; no long-lived
  token exists.
- The package has no runtime dependencies. Development tools are audited in CI.
