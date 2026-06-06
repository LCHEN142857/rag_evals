from __future__ import annotations


def build_auth_headers(token: str | None, header_name: str, header_prefix: str | None) -> dict[str, str]:
    if not token or not token.strip():
        return {}
    value = token.strip()
    if header_prefix:
        value = f"{header_prefix.strip()} {value}"
    return {header_name: value}
