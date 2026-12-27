"""Mask common identifier formats without following links or logging input."""

import re
import unicodedata

MASKING_VERSION = "mask-v1"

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
    text = _QUERY.sub(r"\1?[URL_PARAMS]", text)
    text = _EMAIL.sub("[EMAIL]", text)
    text = _ACCOUNT.sub(r"\1[ACCOUNT]", text)
    text = _CODE.sub(r"\1[CODE]", text)
    text = _PHONE.sub("[PHONE]", text)
    text = _MIXED_CODE.sub("[CODE]", text)
    return _DIGITS.sub("[CODE]", text)
