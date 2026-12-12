"""Make safe URL names from Bulgarian titles."""

import re

CYRILLIC = {
    "а": "a",
    "б": "b",
    "в": "v",
    "г": "g",
    "д": "d",
    "е": "e",
    "ж": "zh",
    "з": "z",
    "и": "i",
    "й": "y",
    "к": "k",
    "л": "l",
    "м": "m",
    "н": "n",
    "о": "o",
    "п": "p",
    "р": "r",
    "с": "s",
    "т": "t",
    "у": "u",
    "ф": "f",
    "х": "h",
    "ц": "ts",
    "ч": "ch",
    "ш": "sh",
    "щ": "sht",
    "ъ": "a",
    "ь": "y",
    "ю": "yu",
    "я": "ya",
}


def slugify(text):
    """Turn a Bulgarian title into a lowercase URL name."""
    translated = "".join(CYRILLIC.get(char, char) for char in (text or "").lower())
    translated = re.sub(r"[^a-z0-9]+", "-", translated).strip("-")
    return translated or "grupa"


def unique_slug(text, exists):
    """Add a number when the URL name is already taken."""
    base = slugify(text)
    candidate = base
    number = 2
    while exists(candidate):
        candidate = f"{base}-{number}"
        number += 1
    return candidate
