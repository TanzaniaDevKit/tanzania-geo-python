"""The public functions. Each one is documented where it is defined."""

from __future__ import annotations

from collections.abc import Sequence

from . import _generated as data
from ._models import DatasetInfo, District, Location, RecordCounts, Region, Ward
from ._normalize import require_str
from ._search import find_by_name, search
from ._store import Index, store

# --- regions ---------------------------------------------------------------------


def get_regions() -> list[Region]:
    """Return all regions, in name order."""
    return list(store.regions.records)


def get_region_by_id(id: str) -> Region | None:
    """Return the region with this identifier, or ``None``."""
    require_str(id, "id")
    return store.regions.by_id.get(id)


def get_region_by_name(name: str) -> Region | None:
    """Return the region with this name, ignoring case, accents and apostrophes; or ``None``."""
    return find_by_name(store.regions, name, None)


def search_regions(
    query: str, *, within: str | None = None, limit: int | None = None, fuzzy: bool = False
) -> list[Region]:
    """Return regions matching the query, best match first."""
    return search([store.regions], query, within, limit, fuzzy)


# --- districts -------------------------------------------------------------------


def get_districts() -> list[District]:
    """Return all districts, in name order."""
    return list(store.districts.records)


def get_district_by_id(id: str) -> District | None:
    """Return the district with this identifier, or ``None``."""
    require_str(id, "id")
    return store.districts.by_id.get(id)


def get_district_by_name(name: str, *, within: str | None = None) -> District | None:
    """Return the district with this name, ignoring case, accents and apostrophes; or ``None``.

    :param within: only consider districts of this region (by ``id``).
    :raises AmbiguousNameError: if several districts share the name.
    """
    return find_by_name(store.districts, name, within)


def get_districts_by_region(region_id: str) -> list[District]:
    """Return the districts of a region, in name order. Empty if the region is unknown."""
    require_str(region_id, "region_id")
    return list(store.districts_in(region_id))


def search_districts(
    query: str, *, within: str | None = None, limit: int | None = None, fuzzy: bool = False
) -> list[District]:
    """Return districts matching the query, best match first."""
    return search([store.districts], query, within, limit, fuzzy)


# --- wards -----------------------------------------------------------------------


def get_wards() -> list[Ward]:
    """Return all wards, in name order."""
    return list(store.wards.records)


def get_ward_by_id(id: str) -> Ward | None:
    """Return the ward with this identifier, or ``None``."""
    require_str(id, "id")
    return store.wards.by_id.get(id)


def get_ward_by_name(name: str, *, within: str | None = None) -> Ward | None:
    """Return the ward with this name, ignoring case, accents and apostrophes; or ``None``.

    Many ward names are shared between districts, so pass ``within`` with a
    district or region identifier.

    :raises AmbiguousNameError: if several wards share the name.
    """
    return find_by_name(store.wards, name, within)


def get_wards_by_district(district_id: str) -> list[Ward]:
    """Return the wards of a district, in name order. Empty if the district is unknown."""
    require_str(district_id, "district_id")
    return list(store.wards_in_district(district_id))


def get_wards_by_region(region_id: str) -> list[Ward]:
    """Return the wards of every district of a region, in name order."""
    require_str(region_id, "region_id")
    return list(store.wards_in_region(region_id))


def search_wards(
    query: str, *, within: str | None = None, limit: int | None = None, fuzzy: bool = False
) -> list[Ward]:
    """Return wards matching the query, best match first."""
    return search([store.wards], query, within, limit, fuzzy)


# --- any level -------------------------------------------------------------------


def get_all_locations() -> list[Location]:
    """Return every record: regions, then districts, then wards, each in name order."""
    return [*store.regions.records, *store.districts.records, *store.wards.records]


def get_location_by_id(id: str) -> Location | None:
    """Return the record of any level with this identifier, or ``None``."""
    require_str(id, "id")
    return store.regions.by_id.get(id) or store.districts.by_id.get(id) or store.wards.by_id.get(id)


def get_parent(id: str) -> Location | None:
    """Return the record one level up. ``None`` for a region or an unknown identifier."""
    record = get_location_by_id(id)
    if record is None or record.parent_id is None:
        return None
    return get_location_by_id(record.parent_id)


def get_children(id: str) -> list[Location]:
    """Return the records directly below this one, in name order.

    Empty for a ward or an unknown identifier.
    """
    require_str(id, "id")
    if id in store.regions.by_id:
        return list(store.districts_in(id))
    if id in store.districts.by_id:
        return list(store.wards_in_district(id))
    return []


def get_location_hierarchy(id: str) -> list[Location] | None:
    """Return the path from the region down to this record, top first.

    The record itself is last. ``None`` for an unknown identifier.
    """
    record = get_location_by_id(id)
    if record is None:
        return None
    path = [record]
    while record is not None and record.parent_id is not None:
        record = get_location_by_id(record.parent_id)
        if record is not None:
            path.insert(0, record)
    return path


def search_locations(
    query: str, *, within: str | None = None, limit: int | None = None, fuzzy: bool = False
) -> list[Location]:
    """Return records of every level matching the query, best match first."""
    indexes: Sequence[Index[Location]] = (store.regions, store.districts, store.wards)
    return search(indexes, query, within, limit, fuzzy)


# --- other -----------------------------------------------------------------------


def get_dataset_info() -> DatasetInfo:
    """Return the versions and record counts of the dataset embedded in this package."""
    return DatasetInfo(
        dataset_version=data.DATASET_VERSION,
        schema_version=data.SCHEMA_VERSION,
        contract_version=data.CONTRACT_VERSION,
        country_code="TZ",
        record_counts=RecordCounts(
            regions=data.REGION_COUNT, districts=data.DISTRICT_COUNT, wards=data.WARD_COUNT
        ),
    )
