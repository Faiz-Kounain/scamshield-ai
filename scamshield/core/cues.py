"""Reviewed vocabulary shared by response construction and offline audit."""

import re
from enum import StrEnum
from typing import NamedTuple

RULES_VERSION = "rules-v1"


class CueId(StrEnum):
    DEPOSIT = "deposit_request"
    CODE = "code_request"
    URGENT = "urgency"
    FEE = "fee"
    GIFT = "gift_cards"
    PAYMENT = "payment"
    PASSWORD = "password_request"
    PAY_NOW = "immediate_payment"
    OTP = "otp_disclosure"
    SECRET = "credential_disclosure"
    PAY = "pay"
    TRANSFER = "transfer"
    BUY = "purchase"
    JOB = "job_condition"
    PRIZE = "prize_condition"
    MANAGER = "manager_claim"
    BANK = "bank_claim"
    SECRETLY = "secrecy"
    THREAT = "threat"
    NOW = "pressure"
    LINK = "link_request"
    LOGIN = "sign_in"
    PARCEL = "parcel_fee"
    PIN = "pin"
    TOKEN = "token"
    LOGIN_INFO = "login_info"
    PASS = "pass"
    CARDS = "cards"
    DEPOSIT_NOUN = "deposit_noun"
    JOB_FEE = "job_fee"
    WIN = "win"
    CEO = "ceo"
    BOSS = "boss"
    CONFIDENTIAL = "confidential"
    TELL = "tell"
    BLOCK = "block"
    FREEZE = "freeze"
    CLOSE = "close"
    SUSPEND = "suspend"
    IMMEDIATE = "immediate"
    CLICK = "click"
    ACCOUNT = "account"
    DELIVERY = "delivery"
    LOGIN_NOUN = "login"
    SEND_FUNDS = "send_funds"
    PAY_FEE = "pay_fee"
    WIRE = "wire"
    REMIT = "remit"
    REQUIRES = "requires"
    CARD = "card"
    FROZEN = "frozen"
    DISCREET = "discreet"
    SECRECY = "secrecy"
    SEPARATE = "separate"
    QUIET = "quiet"
    LOSE = "lose"
    ARREST = "arrest"
    ACTION = "action"
    BLOCKED = "blocked"
    HURRY = "hurry"
    ASAP = "asap"
    URGENTLY = "urgently"
    VISIT = "visit"
    OPEN = "open"
    TAP = "tap"
    VERIFY = "verify"
    FOLLOW = "follow"
    USE = "use"
    UPDATE = "update"
    LOG_IN = "log_in"
    PAYMENT_REQUEST = "payment_request"
    SUBMIT = "submit"
    PURCHASE = "purchase"
    REQUIRE = "require"
    PENALTY = "penalty"
    END = "end"
    REWARD = "reward"
    HIRED = "hired"
    RECRUIT = "recruit"
    LOTTERY = "lottery"
    DECLINE = "decline"
    CONTACT = "contact"
    MINUTES = "minutes"
    DEMAND = "demand"


class Template(NamedTuple):
    phrase: str
    reason: str
    action: str


CHECK = "Pause and contact the organization through a number you already trust."
UNCERTAINTY = "The sender's identity is unverified."
CAMPUS = "Pause payment and check with the placement office through your campus portal."
CARD = "Keep codes and credentials private and call the number on your bank card."
DIRECTORY = "Confirm the request using a number from the company directory."
RETAILER = "Open the retailer's app directly and check the order before paying."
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
    CueId.OTP: Template(
        "otp", "The message asks you to disclose a one-time code.", CARD
    ),
    CueId.SECRET: Template("password", "The message requests your password.", CARD),
    CueId.PAY: Template("pay", "The message requests money.", CHECK),
    CueId.TRANSFER: Template("transfer", "The sender requests a transfer.", CHECK),
    CueId.BUY: Template("buy", "The request involves buying gift cards.", DIRECTORY),
    CueId.JOB: Template(
        "interview", "Payment is presented as a condition for an interview.", CAMPUS
    ),
    CueId.PRIZE: Template(
        "prize", "Payment is presented as a condition for a prize.", CHECK
    ),
    CueId.MANAGER: Template(
        "manager", "The sender claims a workplace role.", DIRECTORY
    ),
    CueId.BANK: Template("bank", "The message invokes a bank's authority.", CARD),
    CueId.SECRETLY: Template(
        "secret", "Secrecy discourages independent checks.", CHECK
    ),
    CueId.THREAT: Template(
        "disconnected", "The message threatens loss of service.", CHECK
    ),
    CueId.NOW: Template("now", "The request creates time pressure.", CHECK),
    CueId.LINK: Template("link", "The message asks you to use a link.", CHECK),
    CueId.LOGIN: Template("sign in", "The message directs you to sign in.", CHECK),
    CueId.PARCEL: Template(
        "parcel", "A delivery charge is associated with a parcel.", RETAILER
    ),
    CueId.PIN: Template("pin", "The sender requests a private PIN.", CARD),
    CueId.TOKEN: Template("code", "The message asks you to disclose a code.", CARD),
    CueId.LOGIN_INFO: Template(
        "credentials", "The message requests private login details.", CARD
    ),
    CueId.PASS: Template("passcode", "The sender asks for a passcode.", CARD),
    CueId.CARDS: Template("gift cards", "The message mentions gift cards.", DIRECTORY),
    CueId.DEPOSIT_NOUN: Template("deposit", "The message mentions a deposit.", CHECK),
    CueId.JOB_FEE: Template("job", "The sender ties payment to a job.", CAMPUS),
    CueId.WIN: Template("winnings", "The sender ties payment to winnings.", CHECK),
    CueId.CEO: Template("ceo", "The sender invokes executive authority.", DIRECTORY),
    CueId.BOSS: Template("boss", "The sender claims workplace authority.", DIRECTORY),
    CueId.CONFIDENTIAL: Template(
        "confidential", "Confidentiality can discourage verification.", CHECK
    ),
    CueId.TELL: Template("tell", "The wording discourages telling others.", CHECK),
    CueId.BLOCK: Template("blocked", "The message threatens a block.", CARD),
    CueId.FREEZE: Template("freeze", "The message mentions a freeze.", CARD),
    CueId.CLOSE: Template("closed", "The message threatens closure.", CARD),
    CueId.SUSPEND: Template("suspended", "The message threatens suspension.", CARD),
    CueId.IMMEDIATE: Template(
        "immediately", "The wording pressures you to act quickly.", CHECK
    ),
    CueId.CLICK: Template("click", "The message prompts a click.", CHECK),
    CueId.ACCOUNT: Template(
        "account", "The account issue needs independent confirmation.", CARD
    ),
    CueId.DELIVERY: Template(
        "delivery", "A delivery charge needs independent confirmation.", RETAILER
    ),
    CueId.LOGIN_NOUN: Template(
        "login", "A login request needs independent confirmation.", CHECK
    ),
    CueId.SEND_FUNDS: Template("send", "The message requests a payment.", CHECK),
    CueId.PAY_FEE: Template("pay a fee", "The sender asks for a fee.", CHECK),
    CueId.WIRE: Template("wire", "The message requests a wire payment.", CHECK),
    CueId.REMIT: Template("remit", "The sender requests money.", CHECK),
    CueId.REQUIRES: Template(
        "requires", "The message describes a required payment.", CHECK
    ),
    CueId.CARD: Template("gift card", "A gift card purchase is requested.", DIRECTORY),
    CueId.FROZEN: Template("frozen", "The message mentions a freeze.", CARD),
    CueId.DISCREET: Template("discreet", "The sender discourages disclosure.", CHECK),
    CueId.SECRECY: Template(
        "secretly", "Secrecy can limit independent verification.", CHECK
    ),
    CueId.SEPARATE: Template(
        "between us", "The wording discourages outside verification.", CHECK
    ),
    CueId.QUIET: Template("quiet", "The request discourages discussion.", CHECK),
    CueId.LOSE: Template("lose", "The wording threatens a loss.", CHECK),
    CueId.ARREST: Template("arrest", "The wording invokes arrest.", CHECK),
    CueId.ACTION: Template(
        "legal action", "The message raises the prospect of legal action.", CHECK
    ),
    CueId.BLOCKED: Template("block", "The wording mentions blocking access.", CARD),
    CueId.HURRY: Template("hurry", "The wording creates pressure.", CHECK),
    CueId.ASAP: Template("asap", "The wording creates pressure.", CHECK),
    CueId.URGENTLY: Template("urgently", "The wording creates pressure.", CHECK),
    CueId.VISIT: Template("visit", "The sender directs you to a destination.", CHECK),
    CueId.OPEN: Template("open", "The sender asks you to open a destination.", CHECK),
    CueId.TAP: Template("tap", "The message asks you to tap a destination.", CHECK),
    CueId.VERIFY: Template(
        "verify", "The message links verification to a supplied destination.", CHECK
    ),
    CueId.FOLLOW: Template(
        "follow", "The message directs you to a destination.", CHECK
    ),
    CueId.USE: Template("use", "The request involves a supplied destination.", CHECK),
    CueId.UPDATE: Template("update", "The message directs you to an update.", CHECK),
    CueId.LOG_IN: Template("log in", "The sender directs you to log in.", CHECK),
    CueId.PAYMENT_REQUEST: Template("make", "The message asks for a payment.", CHECK),
    CueId.SUBMIT: Template("submit", "The sender asks for a payment.", CHECK),
    CueId.PURCHASE: Template("purchase", "The sender requests a purchase.", DIRECTORY),
    CueId.REQUIRE: Template(
        "require", "The sender describes a payment requirement.", CHECK
    ),
    CueId.PENALTY: Template(
        "penalty", "A threatened penalty can create pressure.", CHECK
    ),
    CueId.END: Template("terminated", "The sender threatens termination.", CHECK),
    CueId.REWARD: Template(
        "reward", "The sender makes a reward conditional on payment.", CHECK
    ),
    CueId.HIRED: Template(
        "hired", "The sender associates hiring with payment.", CAMPUS
    ),
    CueId.RECRUIT: Template(
        "recruitment", "The sender associates recruitment with payment.", CAMPUS
    ),
    CueId.LOTTERY: Template("lottery", "The message links a lottery to a fee.", CHECK),
    CueId.DECLINE: Template("suspend", "The sender threatens suspension.", CARD),
    CueId.CONTACT: Template(
        "here", "The request directs you to a supplied destination.", CHECK
    ),
    CueId.MINUTES: Template(
        "minutes", "A short time limit can create pressure.", CHECK
    ),
    CueId.DEMAND: Template("pay", "The message demands a payment.", CHECK),
}


def evidence_pattern(key: CueId) -> re.Pattern[str]:
    """Require whole reviewed phrases with only ordinary sentence punctuation."""
    return re.compile(
        rf"(?<!\S){re.escape(TEMPLATES[key].phrase)}(?=[.,!?;:]?(?:\s|$))"
    )
