"""Decodes the embedded data on first use and keeps the indexes the API needs.

Each level is decoded and indexed separately and only when first asked for, so
a program that only lists regions never builds the 4,080 ward objects.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable, Mapping
from dataclasses import dataclass
from threading import Lock
from typing import Generic, TypeVar

from . import _generated as data
from ._models import District, Location, Region, Ward
from ._normalize import search_key

T = TypeVar("T", Region, District, Ward)
T_co = TypeVar("T_co", bound=Location, covariant=True)


@dataclass(frozen=True, slots=True)
class Index(Generic[T_co]):
    """One level, in name order, with the lookups the API needs."""

    records: tuple[T_co, ...]
    """Records in name order."""
    keys: tuple[str, ...]
    """``keys[i]`` is the search key of ``records[i]``."""
    by_id: Mapping[str, T_co]


def _decode(group: str, prefix: str) -> Iterable[tuple[str, str]]:
    """Split an encoded group into (id, name) pairs. See scripts/generate_data.py."""
    if not group:
        return
    for entry in group.split(";"):
        tail, _, name = entry.partition("|")
        yield (tail[1:] if tail.startswith("=") else prefix + tail), name


def _index(records: list[T]) -> Index[T]:
    ordered = sorted(((search_key(r.name), r.id, r) for r in records), key=lambda e: e[:2])
    return Index(
        records=tuple(entry[2] for entry in ordered),
        keys=tuple(entry[0] for entry in ordered),
        by_id={record.id: record for record in records},
    )


def _group(records: Iterable[T], key_of: Callable[[T], str]) -> dict[str, tuple[T, ...]]:
    groups: dict[str, list[T]] = {}
    for record in records:
        groups.setdefault(key_of(record), []).append(record)
    return {key: tuple(group) for key, group in groups.items()}


class _Store:
    """Lazy, thread-safe holder of the decoded data."""

    def __init__(self) -> None:
        self._lock = Lock()
        self._stored_regions: list[Region] | None = None
        self._stored_districts: list[District] | None = None
        self._regions: Index[Region] | None = None
        self._districts: Index[District] | None = None
        self._wards: Index[Ward] | None = None
        self._districts_of_region: dict[str, tuple[District, ...]] | None = None
        self._wards_of_district: dict[str, tuple[Ward, ...]] | None = None
        self._wards_of_region: dict[str, tuple[Ward, ...]] | None = None

    # -- records, in the order they are stored ---------------------------------
    def _load_regions(self) -> list[Region]:
        if self._stored_regions is None:
            self._stored_regions = [
                Region(id=id_, name=name) for id_, name in _decode(data.REGIONS, "TZ-REG-")
            ]
        return self._stored_regions

    def _load_districts(self) -> list[District]:
        if self._stored_districts is None:
            self._stored_districts = [
                District(id=id_, name=name, parent_id=region.id, region_id=region.id)
                for region, group in zip(self._load_regions(), data.DISTRICTS, strict=True)
                for id_, name in _decode(group, f"TZ-DIS-{region.id[7:]}-")
            ]
        return self._stored_districts

    def _load_wards(self) -> list[Ward]:
        return [
            Ward(
                id=id_,
                name=name,
                parent_id=district.id,
                district_id=district.id,
                region_id=district.region_id,
            )
            for district, group in zip(self._load_districts(), data.WARDS, strict=True)
            for id_, name in _decode(group, f"TZ-WRD-{district.id[7:]}-")
        ]

    # -- indexes ----------------------------------------------------------------
    @property
    def regions(self) -> Index[Region]:
        if self._regions is None:
            with self._lock:
                if self._regions is None:
                    self._regions = _index(self._load_regions())
        return self._regions

    @property
    def districts(self) -> Index[District]:
        if self._districts is None:
            with self._lock:
                if self._districts is None:
                    self._districts = _index(self._load_districts())
        return self._districts

    @property
    def wards(self) -> Index[Ward]:
        if self._wards is None:
            with self._lock:
                if self._wards is None:
                    self._wards = _index(self._load_wards())
        return self._wards

    # -- children, in name order ---------------------------------------------------
    def districts_in(self, region_id: str) -> tuple[District, ...]:
        if self._districts_of_region is None:
            self._districts_of_region = _group(self.districts.records, lambda d: d.region_id)
        return self._districts_of_region.get(region_id, ())

    def wards_in_district(self, district_id: str) -> tuple[Ward, ...]:
        if self._wards_of_district is None:
            self._wards_of_district = _group(self.wards.records, lambda w: w.district_id)
        return self._wards_of_district.get(district_id, ())

    def wards_in_region(self, region_id: str) -> tuple[Ward, ...]:
        if self._wards_of_region is None:
            self._wards_of_region = _group(self.wards.records, lambda w: w.region_id)
        return self._wards_of_region.get(region_id, ())


store = _Store()
