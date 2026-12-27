from collections.abc import AsyncIterable
from contextlib import suppress

from scamshield.core.contracts import MAX_BODY_BYTES, AnalysisRequest


class BodyTooLarge(ValueError):
    """Map to HTTP 413 in the transport layer."""


async def read_analysis(chunks: AsyncIterable[bytes]) -> AnalysisRequest:
    body = bytearray()
    # Leave the exception context before raising a fixed error.
    oversized = False
    with suppress(Exception):
        async for chunk in chunks:
            if len(body) + len(chunk) > MAX_BODY_BYTES:
                oversized = True
                break
            body.extend(chunk)
        else:
            return AnalysisRequest.model_validate_json(body)
    if oversized:
        raise BodyTooLarge("Request too large")
    raise ValueError("Invalid message")
