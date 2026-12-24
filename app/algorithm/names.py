from __future__ import annotations
import re

_STRIP_WORDS = re.compile(
    r"\b(fc|cf|sc|af|afc|fk|sk|bk|rc|ac|as|ss|ud|cd|rcd|ca|sd|ce)\b",
    re.IGNORECASE,
)


def normalise(name: str) -> str:
    """Lowercase team name with common club prefixes/suffixes removed."""
    name = name.lower()
    name = _STRIP_WORDS.sub("", name)
    return re.sub(r"\s+", " ", name).strip()
