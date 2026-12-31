# Contributing

Thank you for helping to improve TanzaniaGeo. It is a free, community-driven
project, and contributions of every kind are welcome: bug fixes, improvements,
tests, documentation, and integrations built on this package.

## Ways to contribute

| You want to | Do this |
|---|---|
| Report a bug in this package | Open an issue with the *Bug report* template |
| Suggest an improvement or a new feature | Open an issue with the *Feature request* template |
| Report a wrong, missing or misplaced place name | Open a _Data correction_ issue in [tanzania-geo-data](https://github.com/TanzaniaDevKit/tanzania-geo-data/issues/new/choose) |
| Fix or add something yourself | Open a pull request; the sections below say what it needs |
| Report a security problem | Follow [SECURITY.md](SECURITY.md); do not open a public issue |

## Where a change belongs

| You want to change | Where |
|---|---|
| A place name, a missing or misplaced ward | The data repository, `tanzania-geo-data`. Never here. |
| What a function returns, how search ranks, how names match | The API contract in the data repository first (`docs/api-contract.md`), then every SDK. |
| Python-specific behaviour: types, packaging, performance, docs | Here. |

`data/` and `src/tanzania_geo/_generated.py` are produced by scripts. A pull
request that edits them by hand will fail CI.

## Working on the code

```bash
uv venv && uv pip install -e . --group dev
ruff check . && ruff format --check .
mypy
pytest
python scripts/check_package.py
```

Requirements for a change:

- All of the above pass.
- New behaviour has a test. Shared behaviour is tested by the contract fixtures;
  Python-specific behaviour goes in `tests/test_api.py`; type behaviour in
  `tests/test_types.py`.
- No runtime dependencies. `scripts/check_package.py` fails if importing the
  installed package loads anything outside the standard library.
- The code must run on Python 3.10. CI tests every supported version.
- Nothing heavy happens at import time. Data is decoded on first use, per level.

## Updating the dataset

1. A new dataset release is made in the data repository.
2. `python scripts/sync_data.py` copies it into `data/` and verifies every checksum.
3. `python scripts/generate_data.py` regenerates `_generated.py`.
4. Update `[tool.tanzania-geo]` in `pyproject.toml`, the version table in
   `README.md`, and `CHANGELOG.md`.
5. Run every check.

Until the data repository publishes tagged releases, `sync_data.py` reads a
local checkout (`../tanzania-geo-data` or `$TANZANIA_GEO_DATA_DIR`). It should
be changed to fetch a tagged release once one exists.

## Versioning

| Change | Version |
|---|---|
| A function removed or renamed; a result changes for the same data | major |
| New function or option; a new dataset minor version | minor |
| Fixes, documentation, performance | patch |
| A new dataset major version (identifiers retired or moved) | major |

## Releasing

A release is a deliberate step taken by a maintainer. Nothing publishes on its own.

1. The status of the bundled dataset is settled in the data repository, and
   `DATA-NOTICE.md` says so. The MIT License of the software does not cover it.
2. In `pyproject.toml`: remove the `Private :: Do Not Upload` classifier.
3. Update `src/tanzania_geo/_version.py` and `CHANGELOG.md`; run every check.
4. Commit, tag `v<version>`, push, and publish a GitHub release for the tag.

Publishing the GitHub release runs `.github/workflows/publish.yml`, which
repeats every check and uploads with PyPI trusted publishing (OIDC). No PyPI
token is stored in the repository. A trusted publisher must first be configured
for the project on pypi.org.

## Conduct and security

See [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) and [SECURITY.md](SECURITY.md).
