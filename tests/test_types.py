"""Static typing tests. They are checked by mypy; pytest only confirms the file imports.

``assert_type`` fails the type check if an inferred type differs. Each
``type: ignore[code]`` marks a line that must be an error: with
``warn_unused_ignores`` (part of strict mode), mypy fails if it ever stops being one.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import tanzania_geo as geo
from tanzania_geo import District, Location, Region, Ward

if TYPE_CHECKING:
    from typing_extensions import assert_type


def check_return_types() -> None:
    if not TYPE_CHECKING:
        return
    assert_type(geo.get_regions(), list[Region])
    assert_type(geo.get_districts(), list[District])
    assert_type(geo.get_wards(), list[Ward])
    assert_type(geo.get_all_locations(), list[Region | District | Ward])

    assert_type(geo.get_region_by_id("x"), Region | None)
    assert_type(geo.get_district_by_id("x"), District | None)
    assert_type(geo.get_ward_by_id("x"), Ward | None)
    assert_type(geo.get_location_by_id("x"), Region | District | Ward | None)

    assert_type(geo.get_region_by_name("x"), Region | None)
    assert_type(geo.get_district_by_name("x", within="y"), District | None)
    assert_type(geo.get_ward_by_name("x", within="y"), Ward | None)

    assert_type(geo.get_districts_by_region("x"), list[District])
    assert_type(geo.get_wards_by_district("x"), list[Ward])
    assert_type(geo.get_wards_by_region("x"), list[Ward])
    assert_type(geo.get_children("x"), list[Region | District | Ward])
    assert_type(geo.get_parent("x"), Region | District | Ward | None)
    assert_type(geo.get_location_hierarchy("x"), list[Region | District | Ward] | None)

    assert_type(geo.search_regions("x"), list[Region])
    assert_type(geo.search_districts("x", limit=3), list[District])
    assert_type(geo.search_wards("x", within="y", fuzzy=True), list[Ward])
    assert_type(geo.search_locations("x"), list[Region | District | Ward])

    assert_type(geo.get_dataset_info(), geo.DatasetInfo)
    assert_type(geo.get_dataset_info().record_counts.wards, int)
    assert_type(geo.search_key("x"), str)
    assert_type(geo.__version__, str)


def check_narrowing(location: Location) -> None:
    if not TYPE_CHECKING:
        return
    if location.level == "ward":
        assert_type(location, Ward)
        assert_type(location.district_id, str)
    elif location.level == "district":
        assert_type(location, District)
        assert_type(location.parent_id, str)
    else:
        assert_type(location, Region)
        assert_type(location.parent_id, None)
    if isinstance(location, Ward):
        assert_type(location.region_id, str)


def check_misuse(region: Region, error: geo.AmbiguousNameError) -> None:
    if not TYPE_CHECKING:
        return
    region.name = "Changed"  # type: ignore[misc]
    region.district_id  # type: ignore[attr-defined]  # noqa: B018
    geo.get_region_by_id(1)  # type: ignore[arg-type]
    geo.search_wards("ma", max=5)  # type: ignore[call-arg]
    geo.search_wards("ma", limit="5")  # type: ignore[arg-type]
    geo.search_wards("ma", "TZ-REG-TANGA")  # type: ignore[call-arg]
    geo.get_region_by_name("Arusha", within="x")  # type: ignore[call-arg]
    assert_type(error.matches, tuple[Region | District | Ward, ...])


def test_typing_checks_are_importable() -> None:
    check_return_types()
    assert callable(check_narrowing)
    assert callable(check_misuse)
