"""Tanzania's regions, districts and wards as an offline, typed lookup library.

    >>> from tanzania_geo import get_regions, get_districts_by_region
    >>> get_regions()[0].name
    'Arusha'
    >>> [d.name for d in get_districts_by_region("TZ-REG-ARUSHA")][:2]
    ['Arumeru', 'Arusha']

The data is embedded in the package: no network and no database are used.
It provides offline lookup, not official verification of administrative areas.
"""

from ._api import (
    get_all_locations,
    get_children,
    get_dataset_info,
    get_district_by_id,
    get_district_by_name,
    get_districts,
    get_districts_by_region,
    get_location_by_id,
    get_location_hierarchy,
    get_parent,
    get_region_by_id,
    get_region_by_name,
    get_regions,
    get_ward_by_id,
    get_ward_by_name,
    get_wards,
    get_wards_by_district,
    get_wards_by_region,
    search_districts,
    search_locations,
    search_regions,
    search_wards,
)
from ._errors import AmbiguousNameError, TanzaniaGeoError
from ._models import DatasetInfo, District, Level, Location, RecordCounts, Region, Ward
from ._normalize import search_key
from ._version import __version__

__all__ = [
    "AmbiguousNameError",
    "DatasetInfo",
    "District",
    "Level",
    "Location",
    "RecordCounts",
    "Region",
    "TanzaniaGeoError",
    "Ward",
    "__version__",
    "get_all_locations",
    "get_children",
    "get_dataset_info",
    "get_district_by_id",
    "get_district_by_name",
    "get_districts",
    "get_districts_by_region",
    "get_location_by_id",
    "get_location_hierarchy",
    "get_parent",
    "get_region_by_id",
    "get_region_by_name",
    "get_regions",
    "get_ward_by_id",
    "get_ward_by_name",
    "get_wards",
    "get_wards_by_district",
    "get_wards_by_region",
    "search_districts",
    "search_key",
    "search_locations",
    "search_regions",
    "search_wards",
]
