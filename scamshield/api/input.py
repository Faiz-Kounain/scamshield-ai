from collections.abc import AsyncIterable
from contextlib import suppress

from scamshield.core.contracts import MAX_BODY_BYTES, AnalysisRequest
from scamshield.core.inputs import decode_json


class InvalidJSON(ValueError):
    """Malformed syntax carries no submitted data."""


class BodyTooLarge(ValueError):
    """Map to HTTP 413 in the transport layer."""


async def read_analysis(chunks: AsyncIterable[bytes]) -> AnalysisRequest:
    body = bytearray()
    # Leave the exception context before raising a fixed error.
    oversized = False
    malformed = False
    with suppress(Exception):
        async for chunk in chunks:
            if len(body) + len(chunk) > MAX_BODY_BYTES:
                oversized = True
                break
            body.extend(chunk)
        else:
            try:
                data = decode_json(body)
            except (ValueError, RecursionError):
                malformed = True
            else:
                return AnalysisRequest.model_validate(data)
    if malformed:
        raise InvalidJSON("Invalid message")
    if oversized:
        raise BodyTooLarge("Request too large")
    raise ValueError("Invalid message")
