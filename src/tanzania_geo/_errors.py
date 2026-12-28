"""Exceptions raised on purpose by this package."""

from __future__ import annotations

from ._models import Location


class TanzaniaGeoError(Exception):
    """Base class of every error this package raises on purpose."""


class AmbiguousNameError(TanzaniaGeoError):
    """Raised by a by-name lookup when several records share the name.

    The package never picks one for you. Narrow the lookup with ``within=``, or
    read the candidates from :attr:`matches`.
    """

    query: str
    """The name that was looked up, as given."""
    matches: tuple[Location, ...]
    """Every record with that name, in name order."""

    def __init__(self, query: str, matches: tuple[Location, ...]) -> None:
        self.query = query
        self.matches = matches
        level = matches[0].level if matches else "location"
        super().__init__(
            f'{len(matches)} {level}s are named "{query}". '
            "Pass within= to choose one, or read error.matches."
        )

    def __reduce__(self) -> tuple[type[AmbiguousNameError], tuple[str, tuple[Location, ...]]]:
        return (type(self), (self.query, self.matches))
