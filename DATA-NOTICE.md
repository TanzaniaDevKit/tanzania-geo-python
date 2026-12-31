# TanzaniaGeo dataset notice

This package contains a copy of the TanzaniaGeo geographical dataset: the names of Tanzania's
regions, districts and wards, which unit each one belongs to, and the
identifiers the project assigns to them.

**The MIT License in [`LICENSE`](https://github.com/TanzaniaDevKit/tanzania-geo-python/blob/main/LICENSE) covers the software. It does not cover the
dataset.** No license has been assigned to the dataset.

## Source attribution

The TanzaniaGeo geographical dataset was compiled by consulting geographical
information published in National Bureau of Statistics (NBS) books and
publications. The project structures this information into developer-friendly
formats to make Tanzanian geographical data easier to access and integrate into
software applications.

Please keep this attribution with any copy of the data.

## What this means

- TanzaniaGeo is an independent community project. NBS does not endorse, own,
  maintain or sponsor it.
- The dataset is not an official register, and its identifiers are not
  government codes.
- The publications consulted are not itemised, and the terms on which the
  information in them may be reused or redistributed have not been established.
  This notice grants no rights in that information.
- The data is provided as it is, without warranty of any kind. The records have
  not been checked one by one against a current official list.

## Where the data is

In the installed package, in the module `tanzania_geo/_generated.py`. In this
repository, the vendored files are in `data/`.

## Current status

The licensing status of the dataset is recorded in
[`LICENSING.md`](https://github.com/TanzaniaDevKit/tanzania-geo-data/blob/main/LICENSING.md) in the
`tanzania-geo-data` repository. Corrections are made there, with evidence, and
reach the SDKs through a new dataset release.
