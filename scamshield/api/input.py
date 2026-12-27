from collections.abc import AsyncIterable
from contextlib import suppress

from pydantic import ValidationError

from scamshield.core.contracts import MAX_BODY_BYTES, AnalysisRequest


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
                return AnalysisRequest.model_validate_json(body)
            except ValidationError as exc:
                malformed = (
                    exc.errors(include_input=False, include_context=False)[0]["type"]
                    == "json_invalid"
                )
    if malformed:
        raise InvalidJSON("Invalid message")
    if oversized:
        raise BodyTooLarge("Request too large")
    raise ValueError("Invalid message")
