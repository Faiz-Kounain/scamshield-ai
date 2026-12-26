from enum import StrEnum
from typing import Annotated, Self

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    StringConstraints,
    field_validator,
    model_validator,
)

from .masking import mask_text

MAX_BODY_BYTES = 32 * 1024
MAX_MESSAGE_LENGTH = 2000
Message = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True, min_length=1, max_length=MAX_MESSAGE_LENGTH
    ),
]
ShortText = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=240)
]
Version = Annotated[str, Field(pattern=r"^[a-zA-Z0-9._-]{1,32}$")]


class Contract(BaseModel):
    model_config = ConfigDict(extra="forbid", hide_input_in_errors=True, frozen=True)


class AnalysisRequest(Contract):
    text: Message = Field(repr=False, exclude=True)


class RiskBand(StrEnum):
    HIGH = "High concern"
    VERIFY = "Verify first"
    UNKNOWN = "Insufficient context"


class Tactic(StrEnum):
    DISCLOSURE = "disclosure"
    PAYMENT = "payment"
    IMPERSONATION = "impersonation"
    PRESSURE = "pressure"
    OTHER = "other"


class SuspiciousCue(Contract):
    id: str = Field(pattern=r"^[a-z][a-z_]{0,47}$")
    excerpt: Annotated[str, Field(max_length=120, min_length=1)]
    reason: ShortText

    @field_validator("excerpt", mode="before")
    @classmethod
    def redact(cls, value: object) -> object:
        return mask_text(value).strip() if isinstance(value, str) else value


class VerificationGuidance(Contract):
    verification_step: ShortText = Field(alias="verificationStep")
    uncertainty: ShortText


class AnalysisResult(VerificationGuidance):
    band: RiskBand
    cues: tuple[SuspiciousCue, ...]
    rules_version: Version = Field(alias="rulesVersion")

    @model_validator(mode="after")
    def require_evidence(self) -> Self:
        if self.band == RiskBand.HIGH and not self.cues:
            raise ValueError("High concern requires evidence")
        return self
