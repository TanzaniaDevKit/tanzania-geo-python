"""The embedded data must be exactly the canonical dataset, nothing added or lost."""

from __future__ import annotations

import dataclasses
from collections.abc import Callable, Sequence
from typing import Any

import pytest
from conftest import read_data

import tanzania_geo as geo


@pytest.mark.parametrize(
    ("file", "get"),
    [
        ("regions.json", geo.get_regions),
        ("districts.json", geo.get_districts),
        ("wards.json", geo.get_wards),
    ],
)
def test_records_decode_to_exactly_the_canonical_records(
    file: str, get: Callable[[], Sequence[Any]]
) -> None:
    decoded = sorted((dataclasses.asdict(record) for record in get()), key=lambda r: r["id"])
    assert decoded == read_data(file)
    # Field order matches the canonical files too, so json.dumps output is identical.
    assert [list(record) for record in decoded] == [list(r) for r in read_data(file)]


def test_versions_and_counts_match_dataset_json() -> None:
    dataset = read_data("dataset.json")
    info = geo.get_dataset_info()
    assert info.dataset_version == dataset["dataset_version"]
    assert info.schema_version == dataset["schema_version"]
    counts = dataclasses.asdict(info.record_counts)
    assert counts == {k: v for k, v in dataset["record_counts"].items() if k != "total"}
    assert len(geo.get_all_locations()) == dataset["record_counts"]["total"] == 4265


def test_identifiers_are_unique_and_parents_exist() -> None:
    everything = geo.get_all_locations()
    ids = {record.id for record in everything}
    assert len(ids) == len(everything)
    for record in everything:
        if isinstance(record, geo.Region):
            assert record.parent_id is None
        else:
            assert record.parent_id in ids
            assert record.region_id in ids


def test_package_version_matches_declared_dataset() -> None:
    assert geo.__version__ == "0.1.0"
    assert geo.get_dataset_info().contract_version == "1.0.0"
