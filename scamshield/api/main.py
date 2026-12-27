"""Transient same-origin analysis. Run Uvicorn with --no-access-log."""

from collections import deque
from collections.abc import Callable
from contextlib import suppress
from math import ceil
from pathlib import Path
from time import monotonic

from fastapi import FastAPI, Request
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from scamshield.core.contracts import MAX_BODY_BYTES
from scamshield.core.detection import analyze
from scamshield.pipeline.contracts import GoldSnapshot

from .input import BodyTooLarge, InvalidJSON, read_analysis

REPORTING = {
    "financialLoss": "Lost money to fraud in India? Call 1930 immediately, then file a complaint on the National Cyber Crime Reporting Portal.",
    "cybercrime": "Report financial loss or other cybercrime through the National Cyber Crime Reporting Portal.",
    "complaintUrl": "https://www.cybercrime.gov.in/",
    "attempt": "For a suspected fraud call, SMS or WhatsApp message in the last 30 days, use Chakshu on Sanchar Saathi.",
    "attemptUrl": "https://www.sancharsaathi.gov.in/",
}
ERRORS = {
    400: "Malformed JSON.",
    413: "Request too large.",
    415: "Send application/json.",
    422: "Provide only text with 1 to 2,000 characters.",
    429: "Too many requests. Try again later.",
    500: "Analysis unavailable.",
}


def failure(status: int, retry: int | None = None) -> JSONResponse:
    headers = {"Cache-Control": "no-store"}
    if retry is not None:
        headers["Retry-After"] = str(retry)
    return JSONResponse({"detail": ERRORS[status]}, status_code=status, headers=headers)


class RateLimit:
    """Single event loop, rolling 60-second window. Retain only peers and times."""

    def __init__(self, limit: int, clock: Callable[[], float]):
        self.limit = limit
        self.clock = clock
        self.clients: dict[str, deque[float]] = {}

    def retry_after(self, peer: str) -> int:
        now = self.clock()
        if peer not in self.clients and len(self.clients) >= 4096:
            self.clients = {
                key: q for key, q in self.clients.items() if q[-1] > now - 60
            }
            if len(self.clients) >= 4096:
                return 60
        hits = self.clients.setdefault(peer, deque())
        while hits and hits[0] <= now - 60:
            hits.popleft()
        if len(hits) >= self.limit:
            return max(1, ceil(hits[0] + 60 - now))
        hits.append(now)
        return 0


async def handle(request: Request, limiter: RateLimit) -> JSONResponse:
    retry = limiter.retry_after(request.client.host if request.client else "unknown")
    if retry:
        return failure(429, retry)
    if (
        request.headers.get("content-type", "").split(";", 1)[0].strip().lower()
        != "application/json"
    ):
        return failure(415)
    length = request.headers.get("content-length")
    if length is not None:
        if not length.isascii() or not length.isdecimal():
            return failure(400)
        digits = length.lstrip("0") or "0"
        if len(digits) > 5 or int(digits) > MAX_BODY_BYTES:
            return failure(413)
    try:
        submission = await read_analysis(request.stream())
    except BodyTooLarge:
        return failure(413)
    except InvalidJSON:
        return failure(400)
    except ValueError:
        return failure(422)
    result = analyze(submission)
    return JSONResponse(
        result.model_dump(by_alias=True, mode="json") | {"reporting": REPORTING},
        headers={"Cache-Control": "no-store"},
    )


ANALYTICS_FILE = Path(__file__).resolve().parents[2] / "build" / "analytics.json"


def create_app(limit: int = 30, clock: Callable[[], float] = monotonic) -> FastAPI:
    if limit < 1:
        raise ValueError("Positive request limit required")
    application = FastAPI()
    limiter = RateLimit(limit, clock)

    @application.post("/api/analyze")
    async def analyze_message(request: Request) -> JSONResponse:
        # Keep validation inputs and unexpected exception chains out of ASGI logs.
        with suppress(Exception):
            return await handle(request, limiter)
        return failure(500)

    @application.get("/analytics.json", include_in_schema=False)
    def analytics() -> JSONResponse:
        # Validate and serialize the aggregate contract. Never serve the build directory.
        headers = {"Cache-Control": "no-store"}
        with suppress(OSError, ValueError):
            data = GoldSnapshot.model_validate_json(
                ANALYTICS_FILE.read_bytes(), strict=True
            )
            if (
                data.production_ready
                and data.intake
                and data.batches == ("demo-01", "demo-02")
            ):
                return JSONResponse(data.model_dump(mode="json"), headers=headers)
        return JSONResponse(
            {"detail": "Demo analytics unavailable."}, status_code=503, headers=headers
        )

    # Serve the two public entry points only when the compiled UI is present.
    dist = Path(__file__).resolve().parents[2] / "web" / "dist"
    if (dist / "index.html").is_file() and (dist / "assets").is_dir():
        application.mount("/assets", StaticFiles(directory=dist / "assets"))

        @application.get("/", include_in_schema=False)
        @application.get("/analytics", include_in_schema=False)
        async def page() -> FileResponse:
            return FileResponse(
                dist / "index.html",
                headers={
                    "Cache-Control": "no-store",
                    "Referrer-Policy": "no-referrer",
                    "Content-Security-Policy": (
                        "default-src 'self'; connect-src 'self'; object-src 'none'; "
                        "base-uri 'none'; frame-ancestors 'none'; form-action 'none'"
                    ),
                },
            )

    return application


app = create_app()
