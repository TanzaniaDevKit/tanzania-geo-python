"""Name lookup and ranked search, as specified by the API contract."""

from __future__ import annotations

from bisect import bisect_left
from collections.abc import Sequence
from typing import TypeVar

from ._errors import AmbiguousNameError
from ._models import District, Location, Ward
from ._normalize import require_str, search_key
from ._store import Index

L = TypeVar("L", bound=Location)


def _is_within(record: Location, ancestor_id: str) -> bool:
    """True when ``record`` lies inside the region or district ``ancestor_id``."""
    if isinstance(record, Ward):
        return ancestor_id in (record.district_id, record.region_id)
    return isinstance(record, District) and record.region_id == ancestor_id


def _check_within(within: object) -> None:
    if within is not None:
        require_str(within, "within")


def _check_limit(limit: object) -> None:
    if limit is None:
        return
    if isinstance(limit, bool) or not isinstance(limit, int):
        raise TypeError(f"limit must be an int, not {type(limit).__name__}")
    if limit < 1:
        raise ValueError(f"limit must be 1 or more, not {limit}")


def _edit_distance(a: str, b: str, maximum: int) -> int:
    """Levenshtein distance; stops early once it must exceed ``maximum``."""
    previous = list(range(len(b) + 1))
    for i, char_a in enumerate(a, 1):
        current = [i]
        for j, char_b in enumerate(b, 1):
            current.append(
                min(previous[j] + 1, current[j - 1] + 1, previous[j - 1] + (char_a != char_b))
            )
        if min(current) > maximum:
            return maximum + 1
        previous = current
    return previous[-1]


def _tolerance(query_key: str) -> int:
    """How many edits a fuzzy match may be away, by query length."""
    if len(query_key) < 4:
        return 0
    return 1 if len(query_key) < 8 else 2


def search(
    indexes: Sequence[Index[L]],
    query: str,
    within: str | None,
    limit: int | None,
    fuzzy: bool,
) -> list[L]:
    """Implement the ranking in the API contract. ``indexes`` are in level order."""
    require_str(query, "query")
    _check_within(within)
    _check_limit(limit)
    q = search_key(query)
    if not q:
        return []
    allowed = _tolerance(q) if fuzzy else 0
    later_word = " " + q
    length = len(q)

    hits: list[tuple[int, int, int, str, str, L]] = []
    for level, index in enumerate(indexes):
        for key, record in zip(index.keys, index.records, strict=True):
            if within is not None and not _is_within(record, within):
                continue
            distance = 0
            if key == q:
                rank = 0
            elif key.startswith(q):
                rank = 1
            elif later_word in key:
                rank = 2
            elif q in key:
                rank = 3
            elif allowed and abs(len(key) - length) <= allowed:
                distance = _edit_distance(q, key, allowed)
                if distance > allowed:
                    continue
                rank = 4
            else:
                continue
            hits.append((rank, distance, level, key, record.id, record))
    hits.sort(key=lambda hit: hit[:5])
    return [hit[5] for hit in hits[:limit]]


def find_by_name(index: Index[L], name: str, within: str | None) -> L | None:
    """Return the single record with this name, ``None`` if none, or raise if several."""
    require_str(name, "name")
    _check_within(within)
    key = search_key(name)
    if not key:
        return None
    matches: list[L] = []
    position = bisect_left(index.keys, key)
    while position < len(index.keys) and index.keys[position] == key:
        record = index.records[position]
        if within is None or _is_within(record, within):
            matches.append(record)
        position += 1
    if len(matches) > 1:
        raise AmbiguousNameError(name, tuple(matches))
    return matches[0] if matches else None
