"""Runs the shared cross-SDK fixtures. Every TanzaniaGeo SDK must pass the same file."""

from __future__ import annotations

import dataclasses
import json
from typing import Any

import pytest
from conftest import read_data

import tanzania_geo as geo

CONTRACT = read_data("contract.json")
CASES: list[dict[str, Any]] = CONTRACT["cases"]

# Contract operation names are this package's function names.
OPERATIONS = {
    "get_regions", "get_districts", "get_wards", "get_all_locations",
    "get_region_by_id", "get_district_by_id", "get_ward_by_id", "get_location_by_id",
    "get_region_by_name", "get_district_by_name", "get_ward_by_name",
    "get_districts_by_region", "get_wards_by_district", "get_wards_by_region",
    "get_parent", "get_children", "get_location_hierarchy",
    "search_regions", "search_districts", "search_wards", "search_locations",
    "search_key", "get_dataset_info",
}  # fmt: skip


def observe(case: dict[str, Any]) -> dict[str, Any]:
    """Reduce a result to the form the fixtures record."""
    expect = case["expect"]
    try:
        result = getattr(geo, case["op"])(**case["args"])
    except geo.AmbiguousNameError as error:
        return {"error": "ambiguous_name", "ids": [match.id for match in error.matches]}
    except (TypeError, ValueError):
        return {"error": "invalid_argument"}
    if "value" in expect:
        if isinstance(result, geo.DatasetInfo):
            info = dataclasses.asdict(result)
            del info["contract_version"]  # not part of contract 1.0.0's get_dataset_info
            return {"value": info}
        return {"value": result}
    if "id" in expect:
        return {"id": result.id if result is not None else None}
    return {"ids": None if result is None else [record.id for record in result]}


def test_fixtures_are_for_this_package() -> None:
    info = geo.get_dataset_info()
    assert CONTRACT["contract_version"] == info.contract_version
    assert CONTRACT["dataset_version"] == info.dataset_version
    assert len(CASES) == CONTRACT["case_count"] == 433


def test_every_contract_operation_is_implemented_and_nothing_else_is_assumed() -> None:
    assert {case["op"] for case in CASES} == OPERATIONS
    assert set(geo.__all__) >= OPERATIONS


@pytest.mark.parametrize(
    "case", CASES, ids=[f"{c['op']} {json.dumps(c['args'], ensure_ascii=True)}" for c in CASES]
)
def test_contract(case: dict[str, Any]) -> None:
    assert observe(case) == case["expect"]
