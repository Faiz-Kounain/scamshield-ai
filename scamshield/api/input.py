from collections.abc import AsyncIterable

from pydantic import ValidationError

from scamshield.core.contracts import MAX_BODY_BYTES, AnalysisRequest


class BodyTooLarge(ValueError):
    """Map to HTTP 413 in the transport layer."""


async def read_analysis(chunks: AsyncIterable[bytes]) -> AnalysisRequest:
    body = bytearray()
    async for chunk in chunks:
        if len(body) + len(chunk) > MAX_BODY_BYTES:
            raise BodyTooLarge("Request too large")
        body.extend(chunk)
    try:
        return AnalysisRequest.model_validate_json(body)
    except ValidationError:
        # Never propagate Pydantic input values or user-controlled field names.
        pass
    raise ValueError("Invalid message")
