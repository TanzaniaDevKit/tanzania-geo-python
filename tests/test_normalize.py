from __future__ import annotations

import pytest
from conftest import read_data

from tanzania_geo import search_key


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("Morogoro", "morogoro"),
        ("  MOROGORO  ", "morogoro"),
        ("Ng'apa", "ngapa"),
        ("NG\u2019APA", "ngapa"),
        ("Dar es Salaam", "dar es salaam"),
        ("dar-es-salaam", "dar es salaam"),
        ('Dule "B"', "dule b"),
        ("S\u00e3o Tom\u00e9", "sao tome"),
        ("Sa\u0303o", "sao"),
        ("Stra\u00dfe", "strasse"),
        ("\u65e5\u672c", ""),
        ("", ""),
        ("\t tab\nnewline ", "tab newline"),
    ],
)
def test_search_key(value: str, expected: str) -> None:
    assert search_key(value) == expected


def test_applies_every_entry_of_the_published_fold_table() -> None:
    table = read_data("search-fold.json")["map"]
    assert len(table) == 176
    for accented, replacement in table.items():
        assert search_key(f"x{accented}y") == f"x{replacement.lower()}y", accented


def test_does_not_use_platform_case_mapping() -> None:
    # U+212A KELVIN SIGN lower-cases to "k" under str.lower(); the contract treats it
    # as a separator. U+0130 is in the fold table and must become a plain "i".
    assert search_key("a\u212ab") == "a b"
    assert search_key("\u0130stanbul") == "istanbul"
    assert search_key("a\u0444b") == "a b"


def test_is_idempotent() -> None:
    for value in ("Mbwemkuru (Machang'anja)", "Oljoro No.5", "  A  B  "):
        assert search_key(search_key(value)) == search_key(value)


@pytest.mark.parametrize("value", [None, 42, b"bytes", ["a"]])
def test_rejects_values_that_are_not_str(value: object) -> None:
    with pytest.raises(TypeError, match="value must be a str"):
        search_key(value)  # type: ignore[arg-type]
