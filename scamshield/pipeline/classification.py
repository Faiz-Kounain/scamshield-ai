"""Production and explicit test-only offline adapters."""

from typing import NamedTuple, Protocol

from scamshield.core.contracts import RiskBand, Tactic
from scamshield.core.cues import RULES_VERSION, CueId
from scamshield.core.detection import classify

NORMALIZATION_VERSION = "normalize-v1"
FIXTURE_VERSION = "synthetic-fixtures-v2"


class Classification(NamedTuple):
    band: RiskBand
    tactic: Tactic
    cue_ids: tuple[CueId, ...] = ()


class Classifier(Protocol):
    @property
    def version(self) -> str: ...

    def classify(self, masked_text: str) -> Classification: ...


def normalize(masked_text: str) -> str:
    return " ".join(masked_text.casefold().split())


# Exact template lookup keeps assignments independent of source IDs and labels.
_FIXTURES = {
    "pay a deposit to unlock your interview.": Classification(
        RiskBand.HIGH, Tactic.PAYMENT, (CueId.DEPOSIT,)
    ),
    "send the code [code] to stop an account freeze.": Classification(
        RiskBand.HIGH, Tactic.DISCLOSURE, (CueId.CODE,)
    ),
    "urgent reminder to submit the library survey.": Classification(
        RiskBand.VERIFY, Tactic.PRESSURE, (CueId.URGENT,)
    ),
    "your order is ready for collection.": Classification(
        RiskBand.UNKNOWN, Tactic.OTHER
    ),
    "the team meeting moved to tuesday.": Classification(
        RiskBand.UNKNOWN, Tactic.OTHER
    ),
    "your parcel requires a delivery fee.": Classification(
        RiskBand.VERIFY, Tactic.PAYMENT, (CueId.FEE,)
    ),
    "i am your manager. buy gift cards in secret.": Classification(
        RiskBand.HIGH, Tactic.IMPERSONATION, (CueId.GIFT,)
    ),
    "never share your password.": Classification(RiskBand.UNKNOWN, Tactic.OTHER),
    "pay a fee to collect your lottery prize.": Classification(
        RiskBand.HIGH, Tactic.PAYMENT, (CueId.FEE,)
    ),
    "urgent account review requested.": Classification(
        RiskBand.VERIFY, Tactic.PRESSURE, (CueId.URGENT,)
    ),
    "please verify a new invoice before payment.": Classification(
        RiskBand.VERIFY, Tactic.PAYMENT, (CueId.PAYMENT,)
    ),
    "reply with your password to restore access.": Classification(
        RiskBand.HIGH, Tactic.DISCLOSURE, (CueId.PASSWORD,)
    ),
    "pay now or your service will be disconnected.": Classification(
        RiskBand.HIGH, Tactic.PAYMENT, (CueId.PAY_NOW,)
    ),
}


class FixtureClassifier:
    version = FIXTURE_VERSION

    def classify(self, masked_text: str) -> Classification:
        return _FIXTURES.get(
            normalize(masked_text), Classification(RiskBand.UNKNOWN, Tactic.OTHER)
        )


class ProductionClassifier:
    version = RULES_VERSION

    def classify(self, masked_text: str) -> Classification:
        decision = classify(masked_text)
        return Classification(decision.band, decision.tactic, decision.cue_ids)
