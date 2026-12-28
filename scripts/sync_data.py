#!/usr/bin/env python3
"""Vendor one release of the canonical dataset into ./data and verify it.

    python scripts/sync_data.py            copy from the data repository, verifying checksums
    python scripts/sync_data.py --verify   verify the vendored copy only (used in CI)

The data repository is ../tanzania-geo-data, or $TANZANIA_GEO_DATA_DIR.
Nothing in ./data is ever edited by hand: corrections are made in the data
repository and arrive here through this script.
"""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import sys
from pathlib import Path
from typing import Any

if sys.version_info >= (3, 11):
    import tomllib
else:  # pragma: no cover - Python 3.10
    tomllib = None

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"

# vendored name -> path in the data repository
DATASET_FILES = {
    "regions.json": "data/generated/regions.json",
    "districts.json": "data/generated/districts.json",
    "wards.json": "data/generated/wards.json",
}
OTHER_FILES = {
    "dataset.json": "data/metadata/dataset.json",
    "contract.json": "fixtures/contract.json",
    "search-fold.json": "fixtures/search-fold.json",
}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def fail(message: str) -> None:
    sys.exit(f"data: {message}")


def declared_versions() -> dict[str, str]:
    """The versions pyproject.toml says this package embeds."""
    text = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    if tomllib is not None:
        table: dict[str, str] = tomllib.loads(text)["tool"]["tanzania-geo"]
        return table
    section = text.split("[tool.tanzania-geo]", 1)[1].split("\n[", 1)[0]
    pairs = (line.split("=", 1) for line in section.splitlines() if "=" in line)
    return {key.strip(): value.strip().strip('"') for key, value in pairs}


def verify() -> tuple[Any, Any]:
    dataset = read_json(DATA / "dataset.json")
    contract = read_json(DATA / "contract.json")
    lock = read_json(DATA / "lock.json")
    for name, source in DATASET_FILES.items():
        expected = dataset["files"].get(source, {}).get("sha256")
        if not expected:
            fail(f"dataset.json has no checksum for {source}")
        if sha256(DATA / name) != expected:
            fail(f"{name} does not match the checksum in dataset.json")
    for name in (*DATASET_FILES, *OTHER_FILES):
        if sha256(DATA / name) != lock["files"].get(name):
            fail(f"{name} does not match data/lock.json; run `python scripts/sync_data.py`")
    if contract["dataset_version"] != dataset["dataset_version"]:
        fail("the contract fixtures were generated for another dataset version")
    declared = declared_versions()
    if declared["dataset-version"] != dataset["dataset_version"]:
        fail(f"pyproject.toml declares dataset {declared['dataset-version']}")
    if declared["contract-version"] != contract["contract_version"]:
        fail(f"pyproject.toml declares contract {declared['contract-version']}")
    return dataset, contract


def sync() -> None:
    source = Path(os.environ.get("TANZANIA_GEO_DATA_DIR", ROOT.parent / "tanzania-geo-data"))
    if not (source / "data/metadata/dataset.json").is_file():
        fail(f"no dataset found at {source}; set TANZANIA_GEO_DATA_DIR")
    DATA.mkdir(exist_ok=True)
    files = {}
    for name, relative in {**DATASET_FILES, **OTHER_FILES}.items():
        shutil.copyfile(source / relative, DATA / name)
        files[name] = sha256(DATA / name)
    dataset = read_json(DATA / "dataset.json")
    contract = read_json(DATA / "contract.json")
    lock = {
        "datasetVersion": dataset["dataset_version"],
        "schemaVersion": dataset["schema_version"],
        "contractVersion": contract["contract_version"],
        "files": files,
    }
    (DATA / "lock.json").write_text(json.dumps(lock, indent=2) + "\n", encoding="utf-8")


def main() -> None:
    if "--verify" not in sys.argv:
        sync()
    dataset, contract = verify()
    print(
        f"data: dataset {dataset['dataset_version']}, contract {contract['contract_version']} "
        f"({contract['case_count']} cases), checksums verified"
    )


if __name__ == "__main__":
    main()
