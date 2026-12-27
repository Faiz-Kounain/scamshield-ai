"""Mask common identifier formats without following links or logging input."""

import re
import unicodedata

MASKING_VERSION = "mask-v2"

# Collapse separator variants only inside identifiers. Keep joiners in prose.
_INVISIBLE = re.compile(
    r"(?<=[\w@.+-])[\u00ad\u200b-\u200f\u202a-\u202e\u2060-\u206f\ufeff]+(?=[\w@.+-])"
)
_NUMERIC_JOIN = re.compile(
    r"(?<=\d)[ \t.\-\u00ad\u2010-\u2015\u2212\u200b-\u200f\u202a-\u202e"
    r"\u2060-\u206f\ufe00-\ufe0f\ufeff]+(?=\d)"
)
_GROUPED = re.compile(r"(?<!\w)\d{1,3}(?:[^\w\n]{1,3}\d{1,3}){2,}(?!\w)")


def unresolved_identifier(masked: str) -> bool:
    return bool(re.search(r"@|\d{4,}", masked) or _GROUPED.search(masked))


_QUERY = re.compile(
    r"(?i)((?:https?://|www\.)[^\s?#]+|\b[\w.-]+\.[a-z]{2,}(?:/[^\s?#]*)?)[?#]\S+"
)
_EMAIL = re.compile(r"(?<![\w.+-])[\w.%+-]+@[\w.-]+\.[a-zA-Z]{2,}\b")
_ACCOUNT = re.compile(
    r"(?i)\b((?:account|acct|a/c|iban|customer|card)\s*"
    r"(?:(?:number|no\.?|id|ending in)\s*)?(?:is\s+)?[:#=-]?\s*)"
    r"(?:\d{2,6}(?:[ -]\d{2,6}){1,5}|(?=[a-z0-9-]*\d)[a-z0-9-]{4,34})(?![\w-])"
)
_CODE = re.compile(
    r"(?i)\b((?:otp|(?:one[- ]time|verification|security|login|access)\s*"
    r"(?:password|code|pin)|code|pin)\b\s*(?:is\s*)?[:#=-]?\s*)"
    r"(?:(?:\d[ -]?){3,7}\d|(?=[a-z0-9-]*\d)[a-z0-9-]{4,12})\b"
)
_PHONE = re.compile(
    r"(?<!\w)(?:\+?\d{1,3}[ .-]?)?\(\d{2,4}\)[ .-]?\d{3,4}[ .-]?\d{4}\b|(?<!\w)\+?(?:\d[ .()-]?){8,14}\d(?!\w)"
)
_MIXED_CODE = re.compile(
    r"(?<![\w-])(?=[A-Za-z0-9]{4,12}\b)(?=[A-Za-z]*\d)[A-Za-z0-9]+(?![\w-])"
)
_DIGITS = re.compile(r"(?<!\w)\d{4,}(?!\w)")


def mask_text(text: str) -> str:
    text = unicodedata.normalize("NFKC", text)
    text = _INVISIBLE.sub(
        lambda m: (
            "" if text[m.start() - 1].isascii() or text[m.end()].isascii() else m[0]
        ),
        text,
    )
    text = _NUMERIC_JOIN.sub("", text)
    text = _QUERY.sub(r"\1?[URL_PARAMS]", text)
    text = _EMAIL.sub("[EMAIL]", text)
    text = _ACCOUNT.sub(r"\1[ACCOUNT]", text)
    text = _CODE.sub(r"\1[CODE]", text)
    text = _PHONE.sub("[PHONE]", text)
    text = _MIXED_CODE.sub("[CODE]", text)
    return _DIGITS.sub("[CODE]", text)
