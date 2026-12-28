"""One readable example per public function, plus behaviour specific to Python.

Exhaustive result checking is done by test_contract.py.
"""

from __future__ import annotations

import copy
import dataclasses
import json
import pickle
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from typing import Any

import pytest

import tanzania_geo as geo

ARUSHA = "TZ-REG-ARUSHA"
ARUMERU = "TZ-DIS-ARUSHA-ARUMERU"
AKHERI = "TZ-WRD-ARUSHA-ARUMERU-AKHERI"


def names(records: Any) -> list[str]:
    return [record.name for record in records]


# --- regions -----------------------------------------------------------------------


def test_get_regions() -> None:
    regions = geo.get_regions()
    assert len(regions) == 31
    assert names(regions)[:3] == ["Arusha", "Dar es Salaam", "Dodoma"]
    assert regions[0] == geo.Region(id=ARUSHA, name="Arusha")
    assert dataclasses.asdict(regions[0]) == {
        "id": ARUSHA, "name": "Arusha", "level": "region", "country_code": "TZ",
        "parent_id": None,
    }  # fmt: skip


def test_get_region_by_id() -> None:
    region = geo.get_region_by_id(ARUSHA)
    assert region is not None
    assert region.name == "Arusha"
    assert geo.get_region_by_id("TZ-REG-NOWHERE") is None
    assert geo.get_region_by_id(ARUMERU) is None
    assert geo.get_region_by_id("tz-reg-arusha") is None


def test_get_region_by_name() -> None:
    for name in ("dar es salaam", "DAR-ES-SALAAM", " Dar  es  Salaam "):
        region = geo.get_region_by_name(name)
        assert region is not None
        assert region.id == "TZ-REG-DAR-ES-SALAAM"
    assert geo.get_region_by_name("Narnia") is None


def test_search_regions() -> None:
    assert names(geo.search_regions("kusini")) == ["Kusini Pemba", "Kusini Unguja"]
    assert names(geo.search_regions("pemba")) == ["Kaskazini Pemba", "Kusini Pemba"]
    assert geo.search_regions("") == []


# --- districts ---------------------------------------------------------------------


def test_get_districts() -> None:
    assert len(geo.get_districts()) == 154


def test_get_district_by_id() -> None:
    assert geo.get_district_by_id(ARUMERU) == geo.District(
        id=ARUMERU, name="Arumeru", parent_id=ARUSHA, region_id=ARUSHA
    )
    assert geo.get_district_by_id(ARUSHA) is None


def test_get_district_by_name() -> None:
    hanang = geo.get_district_by_name("hanang")
    assert hanang is not None
    assert hanang.name == "Hanang'"
    arusha = geo.get_district_by_name("Arusha", within=ARUSHA)
    assert arusha is not None
    assert arusha.id == "TZ-DIS-ARUSHA-ARUSHA"
    assert geo.get_district_by_name("Arusha", within="TZ-REG-TANGA") is None


def test_get_districts_by_region() -> None:
    assert names(geo.get_districts_by_region(ARUSHA)) == [
        "Arumeru", "Arusha", "Karatu", "Longido", "Monduli", "Ngorongoro",
    ]  # fmt: skip
    assert geo.get_districts_by_region("TZ-REG-NOWHERE") == []
    assert geo.get_districts_by_region("") == []


def test_search_districts() -> None:
    assert names(geo.search_districts("kino")) == ["Kinondoni"]


# --- wards -------------------------------------------------------------------------


def test_get_wards() -> None:
    assert len(geo.get_wards()) == 4080


def test_get_ward_by_id() -> None:
    assert geo.get_ward_by_id(AKHERI) == geo.Ward(
        id=AKHERI, name="Akheri", parent_id=ARUMERU, district_id=ARUMERU, region_id=ARUSHA
    )
    assert geo.get_ward_by_id("nope") is None


def test_get_ward_by_name() -> None:
    akheri = geo.get_ward_by_name("akheri")
    assert akheri is not None
    assert akheri.id == AKHERI
    nganzo = geo.get_ward_by_name("Ng\u2019anzo")
    assert nganzo is not None
    assert nganzo.name == "Ng'anzo"
    assert geo.get_ward_by_name("Narnia") is None


def test_get_ward_by_name_refuses_to_guess() -> None:
    with pytest.raises(geo.AmbiguousNameError) as raised:
        geo.get_ward_by_name("Majengo")
    error = raised.value
    assert isinstance(error, geo.TanzaniaGeoError)
    assert error.query == "Majengo"
    assert len(error.matches) == 20
    assert all(isinstance(match, geo.Ward) for match in error.matches)
    assert str(error) == (
        '20 wards are named "Majengo". Pass within= to choose one, or read error.matches.'
    )
    chosen = geo.get_ward_by_name("Majengo", within="TZ-DIS-TANGA-TANGA")
    assert chosen is not None
    assert chosen.id == "TZ-WRD-TANGA-TANGA-MAJENGO"


def test_get_wards_by_district_and_region() -> None:
    assert len(geo.get_wards_by_district(ARUMERU)) == 53
    assert geo.get_wards_by_district(ARUMERU)[0].name == "Akheri"
    assert len(geo.get_wards_by_region(ARUSHA)) == 158
    assert geo.get_wards_by_district(ARUSHA) == []
    assert geo.get_wards_by_region(ARUMERU) == []


def test_search_wards() -> None:
    majengo = geo.search_wards("majengo")
    assert all(ward.name == "Majengo" for ward in majengo[:20])
    assert names(majengo[20:]) == ["Itigi Majengo"]
    assert len(geo.search_wards("majengo", within="TZ-REG-TANGA")) == 3
    assert len(geo.search_wards("ma", limit=5)) == 5
    assert geo.search_wards("majngo") == []
    assert len(geo.search_wards("majngo", fuzzy=True)) == 20


# --- any level ---------------------------------------------------------------------


def test_get_all_locations() -> None:
    everything = geo.get_all_locations()
    assert len(everything) == 4265
    assert [everything[i].level for i in (0, 30, 31, 184, 185)] == [
        "region", "region", "district", "district", "ward",
    ]  # fmt: skip


def test_get_location_by_id() -> None:
    assert isinstance(geo.get_location_by_id(ARUSHA), geo.Region)
    assert isinstance(geo.get_location_by_id(ARUMERU), geo.District)
    assert isinstance(geo.get_location_by_id(AKHERI), geo.Ward)
    assert geo.get_location_by_id("nope") is None


def test_get_location_hierarchy() -> None:
    assert names(geo.get_location_hierarchy(AKHERI)) == ["Arusha", "Arumeru", "Akheri"]
    assert names(geo.get_location_hierarchy(ARUSHA)) == ["Arusha"]
    assert geo.get_location_hierarchy("nope") is None


def test_get_children_and_get_parent() -> None:
    assert geo.get_children(ARUSHA) == geo.get_districts_by_region(ARUSHA)
    assert geo.get_children(ARUMERU) == geo.get_wards_by_district(ARUMERU)
    assert geo.get_children(AKHERI) == []
    assert geo.get_parent(AKHERI) == geo.get_district_by_id(ARUMERU)
    assert geo.get_parent(ARUMERU) == geo.get_region_by_id(ARUSHA)
    assert geo.get_parent(ARUSHA) is None
    assert geo.get_parent("nope") is None


def test_search_locations() -> None:
    results = geo.search_locations("Morogoro")
    assert [(r.level, r.name) for r in results] == [
        ("region", "Morogoro"),
        ("district", "Morogoro"),
    ]
    assert geo.search_locations("dar es salam", fuzzy=True)[0].name == "Dar es Salaam"


def test_get_dataset_info() -> None:
    assert geo.get_dataset_info() == geo.DatasetInfo(
        dataset_version="0.1.0",
        schema_version="1.0.0",
        contract_version="1.0.0",
        country_code="TZ",
        record_counts=geo.RecordCounts(regions=31, districts=154, wards=4080),
    )


# --- records -----------------------------------------------------------------------


def test_records_are_immutable() -> None:
    region = geo.get_regions()[0]
    with pytest.raises(dataclasses.FrozenInstanceError):
        region.name = "Changed"  # type: ignore[misc]
    with pytest.raises((AttributeError, TypeError)):
        region.population = 1  # type: ignore[attr-defined]


def test_lists_are_new_but_share_records() -> None:
    first, second = geo.get_regions(), geo.get_regions()
    assert first is not second
    assert first[0] is second[0]
    first.clear()
    assert len(geo.get_regions()) == 31


def test_records_are_hashable_comparable_and_copyable() -> None:
    ward = geo.get_ward_by_id(AKHERI)
    assert ward is not None
    assert {ward: 1}[ward] == 1
    assert len(set(geo.get_all_locations())) == 4265
    assert copy.deepcopy(ward) == ward
    assert pickle.loads(pickle.dumps(ward)) == ward
    assert dataclasses.replace(ward, name="Other").id == ward.id


def test_records_serialise_to_json() -> None:
    ward = geo.get_ward_by_id(AKHERI)
    assert ward is not None
    assert json.loads(json.dumps(dataclasses.asdict(ward))) == {
        "id": AKHERI, "name": "Akheri", "level": "ward", "country_code": "TZ",
        "parent_id": ARUMERU, "district_id": ARUMERU, "region_id": ARUSHA,
    }  # fmt: skip


def test_ambiguous_name_error_survives_pickling() -> None:
    with pytest.raises(geo.AmbiguousNameError) as raised:
        geo.get_ward_by_name("Majengo", within="TZ-REG-TANGA")
    restored = pickle.loads(pickle.dumps(raised.value))
    assert restored.query == "Majengo"
    assert restored.matches == raised.value.matches
    assert str(restored) == str(raised.value)


# --- argument checking -------------------------------------------------------------

STRING_FUNCTIONS: list[Callable[[Any], Any]] = [
    geo.get_region_by_id, geo.get_region_by_name, geo.get_district_by_id,
    geo.get_district_by_name, geo.get_districts_by_region, geo.get_ward_by_id,
    geo.get_ward_by_name, geo.get_wards_by_district, geo.get_wards_by_region,
    geo.get_location_by_id, geo.get_location_hierarchy, geo.get_children, geo.get_parent,
    geo.search_regions, geo.search_districts, geo.search_wards, geo.search_locations,
]  # fmt: skip


@pytest.mark.parametrize("function", STRING_FUNCTIONS, ids=lambda f: f.__name__)
@pytest.mark.parametrize("value", [None, 42, b"TZ-REG-ARUSHA", ["TZ-REG-ARUSHA"]])
def test_non_string_arguments_raise_type_error(function: Callable[[Any], Any], value: Any) -> None:
    with pytest.raises(TypeError, match="must be a str"):
        function(value)


@pytest.mark.parametrize("limit", [0, -1])
def test_limit_out_of_range_raises_value_error(limit: int) -> None:
    with pytest.raises(ValueError, match="limit must be 1 or more"):
        geo.search_wards("ma", limit=limit)
    with pytest.raises(ValueError, match="limit must be 1 or more"):
        geo.search_wards("", limit=limit)


@pytest.mark.parametrize("limit", [1.5, "5", True])
def test_limit_of_wrong_type_raises_type_error(limit: Any) -> None:
    with pytest.raises(TypeError, match="limit must be an int"):
        geo.search_wards("ma", limit=limit)


def test_within_must_be_a_string() -> None:
    with pytest.raises(TypeError, match="within must be a str"):
        geo.search_wards("ma", within=7)  # type: ignore[arg-type]
    with pytest.raises(TypeError, match="within must be a str"):
        geo.get_ward_by_name("Majengo", within=object())  # type: ignore[arg-type]


def test_options_are_keyword_only() -> None:
    with pytest.raises(TypeError):
        geo.search_wards("ma", "TZ-REG-TANGA")  # type: ignore[call-arg]
    with pytest.raises(TypeError):
        geo.get_ward_by_name("Majengo", "TZ-REG-TANGA")  # type: ignore[call-arg]


def test_first_use_from_many_threads_builds_one_set_of_records() -> None:
    from tanzania_geo._store import _Store

    fresh = _Store()
    with ThreadPoolExecutor(max_workers=8) as pool:
        indexes = list(pool.map(lambda _: fresh.wards, range(32)))
    assert all(index is indexes[0] for index in indexes)
    assert len(indexes[0].records) == 4080
