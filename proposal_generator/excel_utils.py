from __future__ import annotations

from datetime import datetime
from typing import Any, Iterable, List


def excel_cell_text(range_obj) -> str:
    """Return a user-friendly string representation of an Excel cell value."""

    value = range_obj.value
    if value is None:
        return ""

    if isinstance(value, datetime):
        return value.strftime("%Y-%m-%d")

    if isinstance(value, float):
        number_format = getattr(range_obj, "number_format", None)
        if number_format and "%" in str(number_format):
            return f"{value * 100:.2f}%"
        if number_format and any(sym in str(number_format) for sym in [",", "#", "0"]):
            decimal_places = 0
            if "." in str(number_format):
                tail = str(number_format).split(".", 1)[1]
                decimal_places = sum(ch.isdigit() for ch in tail)
            fmt = f"{{:,.{decimal_places}f}}" if decimal_places else "{:,}"
            try:
                return fmt.format(value)
            except ValueError:
                pass

    return str(value)


def excel_table_values(range_obj) -> List[List[str]]:
    """Normalize a rectangular Excel range into a list-of-lists of strings."""

    values = range_obj.value
    if values is None:
        return []

    if not isinstance(values, list):
        return [[str(values)]]

    if values and not isinstance(values[0], list):
        values = [values]

    normalized: List[List[str]] = []
    for row in values:
        normalized.append(["" if cell is None else str(cell) for cell in row])
    return normalized


def flatten(iterable: Iterable[Any]) -> List[Any]:
    flat: List[Any] = []
    for item in iterable:
        if isinstance(item, (list, tuple)):
            flat.extend(flatten(item))
        else:
            flat.append(item)
    return flat
