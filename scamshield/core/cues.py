"""Reviewed vocabulary shared by response construction and offline audit."""

from enum import StrEnum
from typing import NamedTuple


class CueId(StrEnum):
    DEPOSIT = "deposit_request"
    CODE = "code_request"
    URGENT = "urgency"
    FEE = "fee"
    GIFT = "gift_cards"
    PAYMENT = "payment"
    PASSWORD = "password_request"
    PAY_NOW = "immediate_payment"


class Template(NamedTuple):
    phrase: str
    reason: str
    action: str


CHECK = "Pause and contact the organization through a number you already trust."
UNCERTAINTY = "The sender's identity is unverified."
TEMPLATES = {
    CueId.DEPOSIT: Template("pay a deposit", "The message asks for a deposit.", CHECK),
    CueId.CODE: Template(
        "send the code",
        "The message asks for a code.",
        "Keep the code private and check the request in the official app.",
    ),
    CueId.URGENT: Template("urgent", "Urgent wording can create pressure.", CHECK),
    CueId.FEE: Template("fee", "The message mentions a fee.", CHECK),
    CueId.GIFT: Template(
        "buy gift cards",
        "The message requests a gift card purchase.",
        "Confirm the request using a number from the company directory.",
    ),
    CueId.PAYMENT: Template("payment", "The message mentions payment.", CHECK),
    CueId.PASSWORD: Template(
        "reply with your password",
        "The message requests a password.",
        "Keep your password private and open the official app directly.",
    ),
    CueId.PAY_NOW: Template(
        "pay now", "The message requests immediate payment.", CHECK
    ),
}
