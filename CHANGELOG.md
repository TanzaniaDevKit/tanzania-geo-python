# Changelog

This package follows [semantic versioning](https://semver.org). Each release
states the dataset and API contract versions it embeds.

## [0.1.0] - unreleased draft

Dataset 0.1.0 · API contract 1.0.0. Not published.

### Added

- Lookup, listing and search for 31 regions, 154 districts and 4,080 wards.
- `get_regions`, `get_region_by_id`, `get_region_by_name`, `search_regions`.
- `get_districts`, `get_district_by_id`, `get_district_by_name`,
  `get_districts_by_region`, `search_districts`.
- `get_wards`, `get_ward_by_id`, `get_ward_by_name`, `get_wards_by_district`,
  `get_wards_by_region`, `search_wards`.
- `get_all_locations`, `get_location_by_id`, `get_location_hierarchy`,
  `get_children`, `get_parent`, `search_locations`.
- `get_dataset_info`, `search_key`, `AmbiguousNameError`, `TanzaniaGeoError`.
- Search options `within`, `limit` and `fuzzy`.
- Frozen dataclass records `Region`, `District`, `Ward`; inline type hints (`py.typed`).
