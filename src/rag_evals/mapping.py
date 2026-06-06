from __future__ import annotations

from typing import Any


def get_path(data: Any, path: str | None, default: Any = None) -> Any:
    if not path:
        return data
    current = data
    for part in path.split("."):
        if current is None:
            return default
        if isinstance(current, dict):
            current = current.get(part, default)
        elif isinstance(current, list):
            try:
                current = current[int(part)]
            except (ValueError, IndexError):
                return default
        else:
            return getattr(current, part, default)
    return current


def as_list(value: Any) -> list[Any]:
    if value is None:
        return []
    if isinstance(value, list):
        return value
    return [value]


def as_dict(value: Any) -> dict[str, Any]:
    return value if isinstance(value, dict) else {}


def compact_headers(headers: dict[str, str | None]) -> dict[str, str]:
    return {key: value for key, value in headers.items() if value}
