"""Offline fixture assignments only. Replace this adapter before detector release."""

from typing import NamedTuple, Protocol

from scamshield.core.contracts import RiskBand, Tactic


class Classification(NamedTuple):
    band: RiskBand
    tactic: Tactic


class Classifier(Protocol):
    @property
    def version(self) -> str: ...

    def classify(self, masked_text: str) -> Classification: ...


def normalize(masked_text: str) -> str:
    return " ".join(masked_text.casefold().split())


# Exact template lookup keeps assignments independent of source IDs and labels.
_FIXTURES = {
    "pay a deposit to unlock your interview.": Classification(
        RiskBand.HIGH, Tactic.PAYMENT
    ),
    "send the code [code] to stop an account freeze.": Classification(
        RiskBand.HIGH, Tactic.DISCLOSURE
    ),
    "urgent reminder to submit the library survey.": Classification(
        RiskBand.VERIFY, Tactic.PRESSURE
    ),
    "your order is ready for collection.": Classification(
        RiskBand.UNKNOWN, Tactic.OTHER
    ),
    "the team meeting moved to tuesday.": Classification(
        RiskBand.UNKNOWN, Tactic.OTHER
    ),
    "your parcel requires a delivery fee.": Classification(
        RiskBand.VERIFY, Tactic.PAYMENT
    ),
    "i am your manager. buy gift cards in secret.": Classification(
        RiskBand.HIGH, Tactic.IMPERSONATION
    ),
    "never share your password.": Classification(RiskBand.UNKNOWN, Tactic.OTHER),
    "pay a fee to collect your lottery prize.": Classification(
        RiskBand.HIGH, Tactic.PAYMENT
    ),
    "urgent account review requested.": Classification(
        RiskBand.VERIFY, Tactic.PRESSURE
    ),
    "please verify a new invoice before payment.": Classification(
        RiskBand.VERIFY, Tactic.PAYMENT
    ),
    "reply with your password to restore access.": Classification(
        RiskBand.HIGH, Tactic.DISCLOSURE
    ),
    "pay now or your service will be disconnected.": Classification(
        RiskBand.HIGH, Tactic.PAYMENT
    ),
}


class FixtureClassifier:
    version = "synthetic-fixtures-v1"

    def classify(self, masked_text: str) -> Classification:
        return _FIXTURES.get(
            normalize(masked_text), Classification(RiskBand.UNKNOWN, Tactic.OTHER)
        )
