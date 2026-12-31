#!/usr/bin/env python3
"""Build the distributions and test them the way a user would meet them.

    python scripts/check_package.py

1. Build the sdist and the wheel in an isolated environment.
2. Check their metadata (twine) and exactly which files they contain.
3. Install the wheel into a fresh virtual environment with no other packages,
   and run a smoke test against the installed copy, not the source tree.
"""

from __future__ import annotations

import subprocess
import sys
import tarfile
import tempfile
import venv
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

WHEEL_FILES = {
    "tanzania_geo/__init__.py",
    "tanzania_geo/_api.py",
    "tanzania_geo/_errors.py",
    "tanzania_geo/_generated.py",
    "tanzania_geo/_models.py",
    "tanzania_geo/_normalize.py",
    "tanzania_geo/_search.py",
    "tanzania_geo/_store.py",
    "tanzania_geo/_version.py",
    "tanzania_geo/py.typed",
}

SMOKE = """
import sys
from pathlib import Path
before = set(sys.modules)
import tanzania_geo as geo
location = Path(geo.__file__).resolve()
assert "site-packages" in location.parts, f"imported from the source tree: {location}"
assert (location.parent / "py.typed").is_file()
foreign = sorted(name for name in set(sys.modules) - before
                 if name.split(".")[0] not in sys.stdlib_module_names | {"tanzania_geo"})
assert not foreign, f"importing the package pulled in {foreign}"
assert geo.__version__ == VERSION
assert len(geo.get_regions()) == 31 and len(geo.get_wards()) == 4080
assert geo.search_locations("dar es salam", fuzzy=True)[0].name == "Dar es Salaam"
assert [l.name for l in geo.get_location_hierarchy("TZ-WRD-ARUSHA-ARUMERU-AKHERI")] == [
    "Arusha", "Arumeru", "Akheri"]
try:
    geo.get_ward_by_name("Majengo")
except geo.AmbiguousNameError as error:
    assert len(error.matches) == 20
else:
    raise AssertionError("expected AmbiguousNameError")
print(geo.__version__, geo.get_dataset_info().dataset_version)
"""


def run(*command: str | Path, cwd: Path | None = None) -> str:
    result = subprocess.run(command, cwd=cwd, capture_output=True, text=True, check=False)
    if result.returncode:
        sys.exit(f"FAILED: {' '.join(map(str, command))}\n{result.stdout}{result.stderr}")
    return result.stdout


def main() -> None:
    namespace: dict[str, str] = {}
    exec((ROOT / "src/tanzania_geo/_version.py").read_text(encoding="utf-8"), namespace)
    version = namespace["__version__"]

    with tempfile.TemporaryDirectory() as scratch:
        dist = Path(scratch) / "dist"
        run(sys.executable, "-m", "build", "--outdir", dist, ROOT)
        wheel = dist / f"tanzania_geo-{version}-py3-none-any.whl"
        sdist = dist / f"tanzania_geo-{version}.tar.gz"
        built = sorted(path.name for path in dist.iterdir())
        assert built == sorted([wheel.name, sdist.name]), built
        print(f"ok  built {wheel.name} ({wheel.stat().st_size / 1024:.1f} kB) and {sdist.name}")

        run(sys.executable, "-m", "twine", "check", "--strict", wheel, sdist)
        print("ok  twine check --strict")

        with zipfile.ZipFile(wheel) as archive:
            names = set(archive.namelist())
            metadata = archive.read(f"tanzania_geo-{version}.dist-info/METADATA").decode()
            notice = " ".join(
                archive.read(f"tanzania_geo-{version}.dist-info/licenses/DATA-NOTICE.md")
                .decode()
                .split()
            )
        code = {name for name in names if ".dist-info/" not in name}
        licenses = {name.rsplit("/", 1)[1] for name in names if ".dist-info/licenses/" in name}
        assert licenses == {"LICENSE", "DATA-NOTICE.md"}, f"wheel license files: {sorted(licenses)}"
        assert "License-Expression: MIT" in metadata, "the wheel does not declare the MIT license"
        assert "does not cover the dataset" in notice
        assert "National Bureau of Statistics" in notice
        assert code == WHEEL_FILES, f"unexpected wheel contents: {sorted(code ^ WHEEL_FILES)}"
        assert "Requires-Dist" not in metadata, "the wheel declares a runtime dependency"
        assert "Requires-Python: >=3.10" in metadata
        print(f"ok  wheel holds exactly {len(code)} package files and no runtime dependencies")
        print("ok  wheel carries LICENSE (MIT) and DATA-NOTICE.md (MIT does not cover the dataset)")

        with tarfile.open(sdist) as archive:
            members = {name.split("/", 1)[1] for name in archive.getnames() if "/" in name}
        for required in (
            "pyproject.toml",
            "README.md",
            "LICENSE",
            "DATA-NOTICE.md",
            "src/tanzania_geo/__init__.py",
            "tests/test_contract.py",
            "data/contract.json",
            "data/lock.json",
        ):
            assert required in members, f"sdist is missing {required}"
        assert not any(".venv" in name or "__pycache__" in name for name in members)
        print(f"ok  sdist holds {len(members)} entries including tests and fixtures")

        environment = Path(scratch) / "venv"
        venv.EnvBuilder(with_pip=True).create(environment)
        python = environment / ("Scripts/python.exe" if sys.platform == "win32" else "bin/python")
        run(python, "-m", "pip", "install", "--quiet", "--no-index", "--no-deps", wheel)
        output = run(python, "-I", "-c", f"VERSION = {version!r}\n{SMOKE}", cwd=Path(scratch))
        print(f"ok  wheel installs offline into a clean environment and works: {output.strip()}")

    print("\nPackage checks passed.")


if __name__ == "__main__":
    main()
