"""The record types. Instances are immutable, hashable and comparable by value."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal, TypeAlias

Level: TypeAlias = Literal["region", "district", "ward"]
"""The administrative levels in the dataset, from largest to smallest."""


@dataclass(frozen=True, slots=True, kw_only=True)
class Region:
    """A first-level administrative area."""

    id: str
    """Stable identifier. Opaque: never parse it; it is not a government code."""
    name: str
    """Display name, for example ``"Dar es Salaam"``."""
    level: Literal["region"] = "region"
    country_code: Literal["TZ"] = "TZ"
    """ISO 3166-1 alpha-2 country code."""
    parent_id: None = None
    """Regions have no parent record."""


@dataclass(frozen=True, slots=True, kw_only=True)
class District:
    """A second-level area. Some entries are councils rather than districts."""

    id: str
    name: str
    level: Literal["district"] = "district"
    country_code: Literal["TZ"] = "TZ"
    parent_id: str
    """Always equal to :attr:`region_id`."""
    region_id: str


@dataclass(frozen=True, slots=True, kw_only=True)
class Ward:
    """A third-level area. Ward names are unique only within a district."""

    id: str
    name: str
    level: Literal["ward"] = "ward"
    country_code: Literal["TZ"] = "TZ"
    parent_id: str
    """Always equal to :attr:`district_id`."""
    district_id: str
    region_id: str


Location: TypeAlias = Region | District | Ward
"""A record of any level. Narrow it with ``isinstance`` or its ``level``."""


@dataclass(frozen=True, slots=True, kw_only=True)
class RecordCounts:
    regions: int
    districts: int
    wards: int


@dataclass(frozen=True, slots=True, kw_only=True)
class DatasetInfo:
    """Describes the dataset embedded in this version of the package."""

    dataset_version: str
    """Version of the canonical TanzaniaGeo dataset."""
    schema_version: str
    """Version of the record schema."""
    contract_version: str
    """Version of the cross-SDK API contract this package implements."""
    country_code: Literal["TZ"]
    record_counts: RecordCounts
