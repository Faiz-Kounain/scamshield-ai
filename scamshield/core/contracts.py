import re
from collections.abc import Callable
from contextlib import suppress
from enum import StrEnum
from typing import Annotated, Literal, Self

from pydantic import (
    AfterValidator,
    BaseModel,
    ConfigDict,
    Field,
    StringConstraints,
    ValidationInfo,
    model_validator,
)

from .cues import (
    CHECK,
    CONTEXT,
    FORMS,
    INVEST_CHECK,
    MERCHANT,
    TEMPLATES,
    UNCERTAINTY,
    CueId,
    evidence_pattern,
    literal_pattern,
)
from .explanation import INVESTMENTS, PROMOTIONS, summary
from .inputs import visible_message
from .masking import mask_text

MAX_BODY_BYTES = 32 * 1024
MAX_MESSAGE_LENGTH = 2000
Message = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True, min_length=1, max_length=MAX_MESSAGE_LENGTH
    ),
    AfterValidator(visible_message),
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
    model_config = ConfigDict(revalidate_instances="always")

    id: CueId
    excerpt: Annotated[str, Field(max_length=120, min_length=1)]
    reason: ShortText

    @model_validator(mode="after")
    def reviewed(self) -> Self:
        template = TEMPLATES[self.id]
        valid = (
            self.excerpt.lower() in FORMS[self.id]
            if self.id in FORMS
            else self.excerpt == template.phrase
        )
        if not valid or self.reason != template.reason:
            raise ValueError("Unreviewed evidence")
        return self


class VerificationGuidance(Contract):
    verification_step: ShortText = Field(alias="verificationStep")
    uncertainty: ShortText

    @model_validator(mode="after")
    def reviewed_guidance(self) -> Self:
        if self.uncertainty != UNCERTAINTY or self.verification_step not in {
            CHECK,
            *(template.action for template in TEMPLATES.values()),
        }:
            raise ValueError("Unreviewed guidance")
        return self


def _masked_message(request: AnalysisRequest) -> str:
    # Withhold ambiguous email fragments even when a domain is incomplete.
    return re.sub(r"\S*@\S*", "[EMAIL]", mask_text(request.text))


def guidance(ids: tuple[CueId, ...]) -> str:
    if ids and ids[0] in CONTEXT:
        return CONTEXT[ids[0]].action
    # A request for an access secret takes precedence over unrelated pressure.
    if ids and ids[0] in {
        CueId.DIGITS,
        CueId.SIGN_CODE,
        CueId.PASSWORD,
        CueId.SECRET,
        CueId.PASS,
        CueId.LOGIN_INFO,
        CueId.PIN,
        CueId.TOKEN,
        CueId.OTP,
        CueId.CODE,
        CueId.CODES,
        CueId.CVV,
        CueId.ACCESS,
        CueId.CONTROL,
        CueId.SCREEN,
        CueId.BACKUP,
        CueId.RECOVERY,
        CueId.SECURITY_CODE,
        CueId.SECURITY_ANSWER,
        CueId.CARD_DETAILS,
        CueId.CARD_NUMBER,
        CueId.RECOVERY_KEY,
        CueId.PAIRING,
    }:
        for key in (
            CueId.CVV,
            CueId.BANKING,
            CueId.BANK,
            CueId.CREDIT,
            CueId.EMAIL,
            CueId.LOGIN_NOUN,
            CueId.APP,
        ):
            if key in ids:
                return TEMPLATES[key].action
        if ids[0] == CueId.SECRET:
            return TEMPLATES[CueId.PASSWORD].action
        return TEMPLATES[ids[0]].action
    if INVESTMENTS.intersection(ids):
        return INVEST_CHECK
    for key in (
        CueId.KYC,
        CueId.ACCOUNT_LINK,
        CueId.LOCKED,
        CueId.BAND,
        CueId.RESTRICTED,
        CueId.JOINING,
        CueId.NAUKRI,
        CueId.SUPERVISOR,
        CueId.PROTECT,
        CueId.SAFE_ACCOUNT,
        CueId.COLLECT,
        CueId.PAY_YOU,
        CueId.RECEIVE,
        CueId.REIMBURSE,
        CueId.CASHBACK,
        CueId.VACANCY,
        CueId.PLACEMENT,
        CueId.EMPLOYMENT,
        CueId.SHORTLIST,
        CueId.APPOINTMENT,
        CueId.ONBOARDING,
        CueId.APPRENTICE,
        CueId.INTERNSHIP,
        CueId.HIRING,
        CueId.ROLE,
        CueId.POSITION,
        CueId.TRAINEE,
        CueId.WORK,
        CueId.TASKS,
        CueId.JOB,
        CueId.JOB_FEE,
        CueId.HIRED,
        CueId.RECRUIT,
        CueId.OFFER,
        CueId.RECRUITER,
        CueId.GIFT,
        CueId.CARDS,
        CueId.CARD,
        CueId.PARCEL,
        CueId.DELIVERY,
        CueId.COURIER,
        CueId.SHIPPING,
        CueId.BONUS,
        CueId.NEW_NUMBER,
        CueId.IMPERSONATION,
        CueId.RELATIVE,
        CueId.DIRECTOR,
        CueId.CEO,
        CueId.MANAGER,
        CueId.BOSS,
        CueId.BANK,
        CueId.ACCOUNT,
        CueId.FROZEN,
        CueId.FREEZE,
        CueId.BLOCK,
        CueId.CLOSE,
        CueId.SUSPEND,
    ):
        if key in ids:
            return TEMPLATES[key].action
    if {CueId.PRIVATE, CueId.PERSONAL, CueId.ALTERNATE}.intersection(ids):
        return TEMPLATES[CueId.UPI].action
    if {CueId.PAY_NOW, CueId.PAY, CueId.TRANSFER, CueId.WIRE, CueId.REMIT}.intersection(
        ids
    ):
        return TEMPLATES[CueId.UPI].action
    if PROMOTIONS.intersection(ids):
        return MERCHANT
    return TEMPLATES[ids[0]].action if ids else CHECK


class AnalysisResult(VerificationGuidance):
    band: RiskBand
    summary: ShortText | None = None
    cues: tuple[SuspiciousCue, ...]
    rules_version: Literal["contract-v1", "rules-v4", "rules-v5", "rules-v6"] = Field(
        alias="rulesVersion"
    )

    @model_validator(mode="after")
    def require_evidence(self, info: ValidationInfo) -> Self:
        if self.band == RiskBand.HIGH and not self.cues:
            raise ValueError("High concern requires evidence")
        if type(info.context) is not AnalysisRequest:
            raise ValueError("Original request required")
        masked = " ".join(_masked_message(info.context).lower().split())
        ids = {cue.id for cue in self.cues}
        if len(ids) != len(self.cues):
            raise ValueError("Duplicate evidence")
        ordered = tuple(c.id for c in self.cues)
        if (
            self.rules_version in ("rules-v5", "rules-v6") or self.summary is not None
        ) and self.summary != summary(ordered, self.band == RiskBand.HIGH):
            raise ValueError("Unreviewed summary")
        expected = guidance(ordered)
        if self.verification_step != expected:
            raise ValueError("Unrelated guidance")
        for field in (
            self.verification_step,
            self.uncertainty,
            self.summary or "",
            *(cue.reason for cue in self.cues),
        ):
            if field.lower() == masked:
                raise ValueError("Response would echo the submission")
        remaining = masked
        for cue in sorted(self.cues, key=lambda item: -len(item.excerpt)):
            # Only cite entire reviewed phrases, never arbitrary spans or tokens.
            if cue.id in CONTEXT:
                if self.rules_version != "rules-v6":
                    raise ValueError("Incompatible evidence")
                pattern = literal_pattern(cue.excerpt.lower())
            else:
                pattern = evidence_pattern(cue.id)
            remaining, found = pattern.subn(" ", remaining)
            if not found:
                raise ValueError("Unsupported evidence")
        if self.cues and not re.search(r"\w", remaining):
            raise ValueError("Evidence would echo the submission")
        return self


def analyze_request(
    request: AnalysisRequest,
    classify: Callable[
        [str],
        tuple[RiskBand, tuple[CueId, ...]]
        | tuple[RiskBand, tuple[CueId, ...], tuple[str, ...]],
    ],
    *,
    rules_version: Literal[
        "contract-v1", "rules-v4", "rules-v5", "rules-v6"
    ] = "contract-v1",
) -> AnalysisResult:
    """Only accept reviewed cue IDs across the detector boundary."""
    # Discard arbitrary detector errors and validation details before raising.
    with suppress(Exception):
        decision = classify(_masked_message(request))
        band, ids = decision[:2]
        excerpts = (
            decision[2]
            if len(decision) == 3
            else tuple(TEMPLATES[key].phrase for key in ids)
        )
        cues = [
            SuspiciousCue(id=key, excerpt=excerpt, reason=TEMPLATES[key].reason)
            for key, excerpt in zip(ids, excerpts, strict=True)
        ]
        return AnalysisResult.model_validate(
            {
                "band": band,
                "cues": cues,
                "summary": summary(ids, band == RiskBand.HIGH)
                if rules_version in ("rules-v5", "rules-v6")
                else None,
                "verificationStep": guidance(ids),
                "uncertainty": UNCERTAINTY,
                "rulesVersion": rules_version,
            },
            context=request,
        )
    raise ValueError("Analysis unavailable")
