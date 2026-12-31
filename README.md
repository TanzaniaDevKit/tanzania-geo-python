# tanzania-geo

**Geographical data made simple.** Tanzania's regions, districts and wards as an
offline, typed lookup library for Python.

Part of [**TanzaniaGeo**](https://github.com/TanzaniaDevKit), a free,
community-driven developer project that provides consistent, developer-friendly
geographical data for Tanzania. Created by Fikiri SM.

**Documentation:** <https://tanzaniadevkit.github.io/tanzania-geo-docs/sdk/python> ·
[Data explorer](https://tanzaniadevkit.github.io/tanzania-geo-docs/explorer)

- 31 regions, 154 districts, 4,080 wards, embedded in the package
- No network, no database, no dependencies
- Fully typed (`py.typed`), immutable records
- Python 3.10 and later

> **Status: 0.1.0 draft — not published to PyPI.** Until the first release,
> install it from GitHub; see [Install](#install).
>
> This package provides **offline lookup**. It is not government verification or
> an official register of administrative areas; see
> [About the data](#about-the-data).

## Install

`tanzania-geo` is not on PyPI yet. Until its first release, install it from
GitHub:

```bash
pip install "git+https://github.com/TanzaniaDevKit/tanzania-geo-python.git"
```

That installs the current `main` branch. After the first release the command
will be:

```bash
pip install tanzania-geo
```

## Quick start

```python
from tanzania_geo import (
    get_regions,
    get_districts_by_region,
    get_wards_by_district,
    search_locations,
)

regions = get_regions()
# [Region(id='TZ-REG-ARUSHA', name='Arusha', ...), ...]

districts = get_districts_by_region("TZ-REG-ARUSHA")
# Arumeru, Arusha, Karatu, Longido, Monduli, Ngorongoro

wards = get_wards_by_district("TZ-DIS-ARUSHA-ARUMERU")
# 53 wards, in name order

results = search_locations("Morogoro")
# the region Morogoro, then the district Morogoro
```

## Three rules

1. **Store `id`, not `name`.** Names can be corrected in a later release;
   identifiers do not change.
2. **Never parse an `id`.** It is opaque, and it is not a government code. Use
   `region_id`, `district_id` and `parent_id`.
3. **Never identify a ward by name alone.** 244 ward names occur in more than
   one district; `Majengo` occurs in 20. A lookup by name finds 246 ambiguous,
   because it ignores apostrophes: `Kimanga` and `Kimang'a`, and `Ngapa` and
   `Ng'apa`, are different wards that it cannot tell apart.

## Records

| Type | Fields |
|---|---|
| `Region` | `id`, `name`, `level="region"`, `country_code="TZ"`, `parent_id=None` |
| `District` | `id`, `name`, `level="district"`, `country_code="TZ"`, `parent_id`, `region_id` |
| `Ward` | `id`, `name`, `level="ward"`, `country_code="TZ"`, `parent_id`, `district_id`, `region_id` |

`Location` is the union `Region | District | Ward`.

Records are frozen dataclasses: immutable, hashable, comparable by value, and
picklable. Every list is a new list you may sort or filter freely.

```python
import dataclasses, json

ward = get_ward_by_id("TZ-WRD-ARUSHA-ARUMERU-AKHERI")
json.dumps(dataclasses.asdict(ward))   # for an API response
```

## API

### Regions

| Function | Returns |
|---|---|
| `get_regions()` | `list[Region]` |
| `get_region_by_id(id)` | `Region \| None` |
| `get_region_by_name(name)` | `Region \| None` |
| `search_regions(query, **options)` | `list[Region]` |

### Districts

| Function | Returns |
|---|---|
| `get_districts()` | `list[District]` |
| `get_district_by_id(id)` | `District \| None` |
| `get_district_by_name(name, *, within=None)` | `District \| None` |
| `get_districts_by_region(region_id)` | `list[District]` |
| `search_districts(query, **options)` | `list[District]` |

### Wards

| Function | Returns |
|---|---|
| `get_wards()` | `list[Ward]` |
| `get_ward_by_id(id)` | `Ward \| None` |
| `get_ward_by_name(name, *, within=None)` | `Ward \| None` |
| `get_wards_by_district(district_id)` | `list[Ward]` |
| `get_wards_by_region(region_id)` | `list[Ward]` |
| `search_wards(query, **options)` | `list[Ward]` |

### Any level

| Function | Returns |
|---|---|
| `get_all_locations()` | `list[Location]` — regions, then districts, then wards |
| `get_location_by_id(id)` | `Location \| None` |
| `get_location_hierarchy(id)` | `list[Location] \| None` — region first, the record itself last |
| `get_children(id)` | `list[Location]` |
| `get_parent(id)` | `Location \| None` |
| `search_locations(query, **options)` | `list[Location]` |

### Other

| Name | Is |
|---|---|
| `get_dataset_info()` | Dataset, schema and contract versions; record counts |
| `search_key(text)` | The normalised form used for matching |
| `__version__` | The package version |

Every function has a docstring; `help(tanzania_geo.search_wards)` works offline.

## Behaviour

### Not found

A missing record is not an error.

| Call | Result when nothing matches |
|---|---|
| `get_*_by_id`, `get_*_by_name`, `get_parent`, `get_location_hierarchy` | `None` |
| Everything that returns a list | `[]` |

Identifiers are case-sensitive and matched exactly. A level-specific lookup
given another level's identifier returns `None`
(`get_region_by_id("TZ-DIS-ARUSHA-ARUMERU")`).

### Order

Lists are in name order, ignoring case and apostrophes, with ties broken by
`id`. The order is the same on every platform; no locale is involved.

### Names

Names are matched ignoring case, accents, apostrophes and punctuation:

```python
get_district_by_name("hanang")          # Hanang'
get_region_by_name("DAR-ES-SALAAM")     # Dar es Salaam
get_ward_by_name("Ng’anzo")             # Ng'anzo
```

### Ambiguous names

When several records share a name, a by-name lookup raises rather than guess:

```python
from tanzania_geo import AmbiguousNameError, get_ward_by_name

get_ward_by_name("Majengo")
# AmbiguousNameError: 20 wards are named "Majengo".
#   Pass within= to choose one, or read error.matches.

get_ward_by_name("Majengo", within="TZ-DIS-TANGA-TANGA")   # the one in Tanga district

try:
    ward = get_ward_by_name(user_input)
except AmbiguousNameError as error:
    show_choices(error.matches)
```

`within` takes the `id` of a region or district.

### Search

```python
search_wards("kino")                                    # prefix
search_locations("salaam")                              # a later word: Dar es Salaam
search_wards("ma", within="TZ-REG-TANGA", limit=10)
search_locations("morogro", fuzzy=True)                 # a typo still finds Morogoro
```

| Option | Meaning | Default |
|---|---|---|
| `within` | Only records inside this region or district | everywhere |
| `limit` | At most this many results; an `int` of 1 or more | no limit |
| `fuzzy` | Also return near-misses | `False` |

Options are keyword-only.

Results are ranked: exact match, then names starting with the query, then names
in which a later word starts with it, then names containing it, then (with
`fuzzy`) names within one or two edits. Within a rank, regions come before
districts before wards, then name order. An empty query returns `[]`.

Fuzzy matching allows one edit for queries of 4 to 7 characters and two for 8 or
more. Shorter queries are never matched fuzzily.

### Exceptions

| Exception | When |
|---|---|
| `AmbiguousNameError` (a `TanzaniaGeoError`) | A by-name lookup matches several records |
| `TypeError` | An argument has the wrong type, such as an `int` for an `id` |
| `ValueError` | `limit` is less than 1 |

## Recipes

### Dependent dropdowns (registration, delivery or address forms)

```python
from tanzania_geo import get_regions, get_districts_by_region, get_wards_by_district

region_choices = [(r.id, r.name) for r in get_regions()]

def district_choices(region_id: str) -> list[tuple[str, str]]:
    return [(d.id, d.name) for d in get_districts_by_region(region_id)]

def ward_choices(district_id: str) -> list[tuple[str, str]]:
    return [(w.id, w.name) for w in get_wards_by_district(district_id)]
```

An empty or unknown `id` gives an empty list, so an unselected dropdown needs no
special case. `region_choices` can be passed directly as Django `choices`.

### Showing a stored location

Store the ward's `id`. To display it:

```python
from tanzania_geo import get_location_hierarchy

path = get_location_hierarchy("TZ-WRD-ARUSHA-ARUMERU-AKHERI")
", ".join(location.name for location in reversed(path))   # "Akheri, Arumeru, Arusha"
```

### Autocomplete endpoint

```python
from tanzania_geo import get_location_hierarchy, search_locations

def suggest(text: str) -> list[dict[str, str]]:
    return [
        {
            "id": location.id,
            "label": ", ".join(l.name for l in reversed(get_location_hierarchy(location.id))),
        }
        for location in search_locations(text, limit=8, fuzzy=True)
    ]
```

### Validating submitted input

```python
from tanzania_geo import get_ward_by_id

def is_valid_address(region_id: str, district_id: str, ward_id: str) -> bool:
    ward = get_ward_by_id(ward_id)
    return ward is not None and ward.district_id == district_id and ward.region_id == region_id
```

### Filtering your own records by region

```python
from tanzania_geo import get_wards_by_region

ward_ids = {ward.id for ward in get_wards_by_region("TZ-REG-MWANZA")}
in_mwanza = [patient for patient in patients if patient.ward_id in ward_ids]
```

### Using with pandas

```python
import dataclasses
import pandas as pd
from tanzania_geo import get_wards

wards = pd.DataFrame(dataclasses.asdict(ward) for ward in get_wards())
```

pandas is not a dependency of this package.

## Size and speed

Measured on Python 3.15, Apple silicon.

| | |
|---|---|
| Wheel | 45 kB |
| `import tanzania_geo` | about 15 ms |
| First use of wards (decodes districts and wards, once) | about 25 ms, 1.5 MB |
| Lookup by `id` | about 0.1 µs |
| Search across every level | about 0.5 ms (about 6 ms with `fuzzy`) |

Data is decoded on first use, per level. A program that only lists regions never
builds the ward records. First use is thread-safe.

## Compatibility

| | |
|---|---|
| Python | 3.10, 3.11, 3.12, 3.13, 3.14, 3.15 |
| Implementations | CPython. No C extensions, so others should work; not tested. |
| Type checkers | Ships `py.typed`; checked with mypy in strict mode |
| Dependencies | None |

## Data and versions

This package embeds one release of the canonical TanzaniaGeo dataset, which is
maintained in the [tanzania-geo-data](https://github.com/TanzaniaDevKit/tanzania-geo-data) repository.

| Package | Dataset | API contract |
|---|---|---|
| 0.1.0 | 0.1.0 | 1.0.0 |

```python
from tanzania_geo import get_dataset_info

get_dataset_info()
# DatasetInfo(dataset_version='0.1.0', schema_version='1.0.0', contract_version='1.0.0',
#             country_code='TZ', record_counts=RecordCounts(regions=31, districts=154, wards=4080))
```

Every TanzaniaGeo SDK implements the same API contract ([`docs/api-contract.md`](https://github.com/TanzaniaDevKit/tanzania-geo-data/blob/main/docs/api-contract.md)
in the data repository) and passes the same 433 shared test cases, so a query
gives the same answer in Python, JavaScript, PHP and Dart.

Data problems (a misspelled, missing or misplaced ward) are fixed in the
dataset, not here. Please report them to the
[tanzania-geo-data](https://github.com/TanzaniaDevKit/tanzania-geo-data/issues/new/choose) repository with its
_Data correction_ issue template.

## About the data

The TanzaniaGeo geographical dataset was compiled by consulting geographical
information published in National Bureau of Statistics (NBS) books and
publications. The project structures this information into developer-friendly
formats to make Tanzanian geographical data easier to access and integrate into
software applications.

TanzaniaGeo is an independent community project. NBS does not endorse, own,
maintain or sponsor it, and the records have not been checked one by one against
a current official list. Open data-quality questions are listed in
[`docs/data-quality.md`](https://github.com/TanzaniaDevKit/tanzania-geo-data/blob/main/docs/data-quality.md) in the
`tanzania-geo-data` repository.

## Development

```bash
uv venv && uv pip install -e . --group dev      # or: python -m venv .venv && pip install -e . --group dev
```

| Command | Does |
|---|---|
| `python scripts/sync_data.py` | Copy a dataset release from `../tanzania-geo-data` into `data/`, verifying checksums |
| `python scripts/generate_data.py` | Regenerate `src/tanzania_geo/_generated.py` from `data/` |
| `python scripts/sync_data.py --verify && python scripts/generate_data.py --check` | Verify both are current |
| `ruff check . && ruff format --check .` | Lint and format check |
| `mypy` | Strict type check of source, tests and scripts, including static typing tests |
| `pytest` | Unit tests and the 433 contract cases |
| `python scripts/check_package.py` | Build sdist and wheel, check contents, install into a clean environment |

`data/` and `src/tanzania_geo/_generated.py` are never edited by hand.

## TanzaniaGeo repositories

| Repository | What it is |
|---|---|
| [tanzania-geo-data](https://github.com/TanzaniaDevKit/tanzania-geo-data) | The canonical dataset, the API contract and the cross-SDK checks |
| [tanzania-geo-js](https://github.com/TanzaniaDevKit/tanzania-geo-js) | JavaScript and TypeScript SDK |
| [tanzania-geo-python](https://github.com/TanzaniaDevKit/tanzania-geo-python) | Python SDK |
| [tanzania-geo-php](https://github.com/TanzaniaDevKit/tanzania-geo-php) | PHP SDK |
| [tanzania-geo-laravel](https://github.com/TanzaniaDevKit/tanzania-geo-laravel) | Laravel integration |
| [tanzania-geo-dart](https://github.com/TanzaniaDevKit/tanzania-geo-dart) | Dart and Flutter SDK |
| [tanzania-geo-docs](https://github.com/TanzaniaDevKit/tanzania-geo-docs) | Documentation and data explorer |

## Contributing

TanzaniaGeo is a community project: corrections, improvements, tests,
documentation and integrations are welcome. Report a bug or suggest a feature
with this repository's issue templates, and see
[CONTRIBUTING.md](CONTRIBUTING.md) for how to set up, what a change needs and
where each kind of change belongs.

## Releasing

Nothing is published automatically, and nothing has been published yet.
`pyproject.toml` carries the classifier `Private :: Do Not Upload`, which makes
PyPI reject any upload. The first release needs the status of the bundled dataset
to be settled (the MIT License of the software does not cover it), that
classifier removed, and a GitHub release published by a maintainer. See [CONTRIBUTING.md](CONTRIBUTING.md#releasing).

## License

The software in this repository is released under the [MIT License](https://github.com/TanzaniaDevKit/tanzania-geo-python/blob/main/LICENSE).
Copyright (c) 2026 Fikiri SM.

**The MIT License does not cover the geographical dataset** embedded in this
package. No license has been assigned to the dataset. Its source attribution and
status are in [DATA-NOTICE.md](https://github.com/TanzaniaDevKit/tanzania-geo-python/blob/main/DATA-NOTICE.md), and
[`LICENSING.md`](https://github.com/TanzaniaDevKit/tanzania-geo-data/blob/main/LICENSING.md) in
the `tanzania-geo-data` repository records what is still to be settled.
