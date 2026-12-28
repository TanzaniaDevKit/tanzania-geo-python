"""The search key: the normalised form used to match and sort names."""

from __future__ import annotations

import re

from ._generated import FOLD

# One translation table does steps 1 to 4 of the contract:
#   1. delete combining marks U+0300-U+036F
#   2. replace accented Latin letters using the fold table
#   3. lower-case A-Z (ASCII only: no str.lower(), no casefold())
#   4. delete apostrophes and quotation marks
_TABLE: dict[int, str | None] = {
    **{ord(char): replacement.lower() for char, replacement in FOLD.items()},
    **{code: chr(code + 32) for code in range(ord("A"), ord("Z") + 1)},
    **dict.fromkeys(range(0x0300, 0x0370)),
    **dict.fromkeys(map(ord, "'\"\u2018\u2019\u02bc`\u00b4")),
}
# Step 5: every run of anything else becomes one space.
_SEPARATORS = re.compile("[^a-z0-9]+")


def require_str(value: object, parameter: str) -> None:
    if not isinstance(value, str):
        raise TypeError(f"{parameter} must be a str, not {type(value).__name__}")


def search_key(value: str) -> str:
    """Return the normalised form used to match and sort names.

    Case-insensitive, accent-insensitive and apostrophe-insensitive::

        >>> search_key("NG\u2019APA") == search_key("ngapa")
        True
        >>> search_key("Dar-es-Salaam")
        'dar es salaam'

    The result is identical in every TanzaniaGeo SDK. It deliberately avoids
    Unicode normalisation and ``str.lower()``, whose results for unusual input
    differ between platforms.
    """
    require_str(value, "value")
    return _SEPARATORS.sub(" ", value.translate(_TABLE)).strip(" ")
