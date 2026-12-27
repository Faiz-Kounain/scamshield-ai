"""Strict input decoding shared by the API and synthetic ingestion."""

import json
import unicodedata


def _unique(pairs: list[tuple[str, object]]) -> dict[str, object]:
    values: dict[str, object] = {}
    for key, value in pairs:
        if key in values:
            raise ValueError("Duplicate key")
        values[key] = value
    return values


def _invalid_constant(_: str) -> None:
    raise ValueError("Invalid JSON constant")


def decode_json(data: bytes | bytearray) -> object:
    # json.loads accepts lone surrogate escapes even after UTF-8 decoding.
    result = json.loads(
        data.decode("utf-8"),
        object_pairs_hook=_unique,
        parse_constant=_invalid_constant,
    )
    if isinstance(result, dict):
        for item in (*result.keys(), *result.values()):
            if isinstance(item, str):
                item.encode("utf-8")
    return result


def visible_message(text: str) -> str:
    if not any(
        unicodedata.category(c)[0] in "LNPS"
        and c not in "\u115f\u1160\u2800\u3164\uffa0"
        for c in text
    ) or any(unicodedata.category(c) == "Cc" and not c.isspace() for c in text):
        raise ValueError("Provide visible message text")
    return text
