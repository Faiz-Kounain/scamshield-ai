"""Reviewed vocabulary shared by response construction and offline audit."""

import re
from enum import StrEnum, unique
from typing import NamedTuple

RULES_VERSION = "rules-v5"


@unique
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
    BUY = "buy"
    JOB = "job_condition"
    PRIZE = "prize_condition"
    MANAGER = "manager_claim"
    BANK = "bank_claim"
    SECRETLY = "secret_word"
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
    CVV = "cvv"
    RECOVERY = "recovery"
    BACKUP = "backup"
    CODES = "codes"
    ACCESS = "access"
    SCREEN = "screen"
    CONTROL = "control"
    APPROVE = "approve"
    AUTHORIZE = "authorize"
    SCAN = "scan"
    QR = "qr"
    REFUND = "refund"
    PERSONAL = "personal"
    PRIVATE = "private"
    WALLET = "wallet"
    MOVE = "move"
    CASH = "cash"
    FUNDS = "funds"
    MONEY = "money"
    CHARGE = "charge"
    FINE = "fine"
    RECRUITER = "recruiter"
    OFFER = "offer"
    COURIER = "courier"
    SHIPPING = "shipping"
    OFFICER = "officer"
    POLICE = "police"
    DIRECTOR = "director"
    SUPPORT = "support"
    NEW_NUMBER = "new_number"
    IMPERSONATION = "impersonation"
    RELATIVE = "relative"
    BYPASS = "bypass"
    EXPOSE = "expose"
    DELETE = "delete"
    DESTROY = "destroy"
    FEES = "fees"
    BANKING = "banking"
    APP = "app"
    EMAIL = "email"
    DEBIT = "debit"
    CREDIT = "credit"
    WARN = "arrested"
    ALTERNATE = "different account"
    ADVANCE = "upfront"
    LOAN = "loan"
    GRANT = "grant"
    COMMISSION = "commission"
    WITHDRAW = "withdraw"
    ESCROW = "escrow"
    PROTECT = "protect"
    SAFE_ACCOUNT = "safe account"
    IDENTITY = "identity"
    CARD_DETAILS = "card details"
    CARD_NUMBER = "card number"
    SECURITY_CODE = "security code"
    SECURITY_ANSWER = "security answer"
    RECOVERY_KEY = "recovery key"
    REDIRECT = "redirect"
    RECHARGE = "recharge"
    PREPAY = "prepay"
    TOP_UP = "top up"
    RELEASE = "release"
    PROCESSING = "processing fee"
    APPOINTMENT = "appointment"
    ONBOARDING = "onboarding"
    POSITION = "position"
    INTERNSHIP = "internship"
    TRAINEE = "trainee"
    APPRENTICE = "apprentice"
    HIRING = "hiring"
    WORK = "work"
    EARNING = "earning"
    EARNINGS = "earnings"
    TASKS = "tasks"
    ROLE = "role"
    BOND = "bond"
    KIT = "kit"
    PASS_ITEM = "pass_item"
    PURCHASE_ITEM = "purchase_item"
    BUY_ITEM = "buy_item"
    MANDATORY = "mandatory"
    REQUIRED = "required"
    MUST_PAY = "must_pay"
    PAYING = "paying"
    ADD_FUNDS = "add_funds"
    PAYOUT = "payout"
    RETURNS = "returns"
    PROCEEDS = "proceeds"
    INVESTMENT = "investment"
    CASHBACK = "cashback"
    REIMBURSE = "reimburse"
    COLLECT = "collect"
    ACCEPT = "accept"
    PAY_YOU = "pay_you"
    RECEIVE = "receive"
    UPI = "upi"
    PAIRING = "pairing"
    HINDI_SEND = "hindi_send"
    HINDI_TELL = "hindi_tell"
    VACANCY = "vacancy"
    PLACEMENT = "placement"
    EMPLOYMENT = "employment"
    SHORTLIST = "shortlisting"
    CONTINGENT = "contingent"
    CONDITIONAL = "conditional"
    SUBJECT_TO = "subject_to"
    DEPENDS = "depends"
    SCREENSHOT = "screenshot"
    PHOTO = "photo"
    IMAGE = "image"
    VALID_FOR = "valid_for"
    ENDS_IN = "ends_in"
    ENDS_TODAY = "ends_today"
    AUTHENTICATOR = "authenticator"
    DIGITS = "digits"
    REMAINING = "remaining"
    MINS = "mins"
    ACT_NOW = "act_now"
    LIMITED = "limited"
    LAST = "last"
    FEW = "few"
    SALE = "sale"
    DISCOUNT = "discount"
    LIMITED_TIME = "limited_time"
    TODAY_ONLY = "today_only"
    SIRF = "sirf"
    TONIGHT = "tonight"
    MIDNIGHT = "midnight"
    EXPIRES = "expires"
    QUICK = "quick"
    ABHI = "abhi"
    SHOP = "shop"
    LOCKED = "locked"
    BAND = "band"
    KYC = "kyc"
    RESTORE = "restore"
    REACTIVATE = "reactivate"
    RESTRICTED = "restricted"
    ACCOUNT_LINK = "account_link"
    SUPERVISOR = "supervisor"
    SKIP = "skip"
    BHEJO = "bhejo"
    NAUKRI = "naukri"
    TELL_HI = "tell_hi"
    JAMA = "jama"
    JOINING = "joining"
    FIRST_HI = "first_hi"
    BONUS = "bonus"
    ALONG = "along"
    SIGN_CODE = "sign_code"
    GUARANTEED = "guaranteed"
    RISK_FREE = "risk_free"
    INVEST = "invest"
    FUND_OFFER = "fund_offer"
    SHARE_HI = "share_hi"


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
SERVICE = "Keep access details private and check the request in the service's official app, opened independently."
KNOWN = "Pause and call the person on a number you already have, away from this conversation."
CODE_CHECK = "Keep the code private. Open the official app independently or, for banking, call the number on your bank card."
HIRING = "Pause payment. Check the role through the employer's published careers page or your campus placement office."
PAYMENT_CHECK = "Pause the transaction. Open a payment app you trust directly and check whether money would leave your account."
MERCHANT = "Open the retailer's app or type its known address yourself. Check the offer and terms there."
INVEST_CHECK = "Check the investment and provider through the relevant regulator's public register, opened independently. Pause any transfer."
TEMPLATES = {
    CueId.VALID_FOR: Template(
        "valid for", "The offer has a short time limit.", MERCHANT
    ),
    CueId.ENDS_IN: Template(
        "ends in", "A short countdown can discourage checks.", CHECK
    ),
    CueId.ENDS_TODAY: Template(
        "ends today", "A same-day deadline can create pressure.", CHECK
    ),
    CueId.AUTHENTICATOR: Template(
        "authenticator",
        "An authenticator can generate private sign-in codes.",
        CODE_CHECK,
    ),
    CueId.DIGITS: Template(
        "digits",
        "The sender asks you to relay digits from an authenticator.",
        CODE_CHECK,
    ),
    CueId.REMAINING: Template(
        "left", "A low remaining quantity can create pressure to act.", MERCHANT
    ),
    CueId.MINS: Template("mins", "A short deadline can discourage checks.", CHECK),
    CueId.ACT_NOW: Template("act now", "The message urges immediate action.", CHECK),
    CueId.LIMITED: Template(
        "limited stock", "A stock limit can push a quick purchase.", MERCHANT
    ),
    CueId.LAST: Template(
        "last chance", "A final opportunity can discourage comparison.", MERCHANT
    ),
    CueId.FEW: Template(
        "only a few left", "Scarcity can put pressure on a decision.", MERCHANT
    ),
    CueId.SALE: Template("sale", "The message promotes a sale.", MERCHANT),
    CueId.DISCOUNT: Template(
        "discount", "A discount can be an incentive to act.", MERCHANT
    ),
    CueId.LIMITED_TIME: Template(
        "limited time", "The offer uses a time limit.", MERCHANT
    ),
    CueId.TODAY_ONLY: Template(
        "today only", "The offer sets a same-day deadline.", MERCHANT
    ),
    CueId.SIRF: Template(
        "sirf aaj", "The offer is described as available only today.", MERCHANT
    ),
    CueId.TONIGHT: Template(
        "ends tonight", "The deadline leaves little time to check.", CHECK
    ),
    CueId.MIDNIGHT: Template("before midnight", "The message sets a deadline.", CHECK),
    CueId.EXPIRES: Template("expires", "An expiry can create pressure to act.", CHECK),
    CueId.QUICK: Template("jaldi", "The wording urges a quick decision.", CHECK),
    CueId.ABHI: Template("abhi", "The message calls for action now.", CHECK),
    CueId.SHOP: Template(
        "shop here", "The message directs you to a shopping destination.", MERCHANT
    ),
    CueId.LOCKED: Template("locked", "The message describes a loss of access.", CARD),
    CueId.BAND: Template(
        "band ho jayega", "The wording threatens a loss of access.", CARD
    ),
    CueId.KYC: Template("kyc", "The message refers to identity verification.", CARD),
    CueId.RESTORE: Template(
        "restore", "The message directs you to restore access.", CARD
    ),
    CueId.REACTIVATE: Template(
        "reactivate", "The request concerns restoring access.", CARD
    ),
    CueId.RESTRICTED: Template(
        "restricted", "The message mentions restricted access.", CARD
    ),
    CueId.ACCOUNT_LINK: Template(
        "account", "An account access issue is linked to a supplied destination.", CARD
    ),
    CueId.SUPERVISOR: Template(
        "supervisor", "The message invokes a workplace role.", DIRECTORY
    ),
    CueId.SKIP: Template(
        "skip approval", "The request discourages normal approval checks.", DIRECTORY
    ),
    CueId.NAUKRI: Template(
        "naukri", "The message ties a payment to employment.", HIRING
    ),
    CueId.BHEJO: Template("bhejo", "The wording asks you to send something.", CHECK),
    CueId.TELL_HI: Template(
        "batao", "The wording asks you to disclose information.", CODE_CHECK
    ),
    CueId.JAMA: Template("jama karo", "The wording asks for a deposit.", HIRING),
    CueId.JOINING: Template(
        "joining letter", "The message links a charge to a hiring document.", HIRING
    ),
    CueId.FIRST_HI: Template("pehle", "The message asks for payment first.", HIRING),
    CueId.BONUS: Template(
        "bonus", "A bonus is tied to an advance cost.", PAYMENT_CHECK
    ),
    CueId.ALONG: Template(
        "pass along", "The message asks you to relay information.", CODE_CHECK
    ),
    CueId.SIGN_CODE: Template(
        "sign-in code", "The request involves a private login code.", CODE_CHECK
    ),
    CueId.GUARANTEED: Template(
        "guaranteed returns",
        "A promise of certain gains deserves scrutiny.",
        INVEST_CHECK,
    ),
    CueId.RISK_FREE: Template(
        "risk-free", "The offer downplays investment risk.", INVEST_CHECK
    ),
    CueId.INVEST: Template(
        "invest", "The message encourages an investment.", INVEST_CHECK
    ),
    CueId.FUND_OFFER: Template(
        "investment", "The message describes an investment opportunity.", INVEST_CHECK
    ),
    CueId.SHARE_HI: Template(
        "share karo", "The request asks you to share private information.", CODE_CHECK
    ),
    CueId.VACANCY: Template(
        "vacancy", "A charge is linked to getting a vacancy.", HIRING
    ),
    CueId.PLACEMENT: Template(
        "placement", "Money is requested as a condition of placement.", HIRING
    ),
    CueId.EMPLOYMENT: Template(
        "employment", "A payment is linked to starting employment.", HIRING
    ),
    CueId.SHORTLIST: Template(
        "shortlisting", "A cost is linked to shortlisting an applicant.", HIRING
    ),
    CueId.CONTINGENT: Template(
        "contingent on", "The opportunity depends on an up-front cost.", HIRING
    ),
    CueId.CONDITIONAL: Template(
        "conditional on", "An expense is presented as a prerequisite for work.", HIRING
    ),
    CueId.SUBJECT_TO: Template("subject to", "The offer is tied to a charge.", HIRING),
    CueId.DEPENDS: Template(
        "depends on", "The work opportunity depends on a charge.", HIRING
    ),
    CueId.SCREENSHOT: Template(
        "screenshot", "A screenshot can expose private access details.", SERVICE
    ),
    CueId.PHOTO: Template(
        "photo", "A photo can reveal private access details.", SERVICE
    ),
    CueId.IMAGE: Template(
        "image", "An image can reveal private access details.", SERVICE
    ),
    CueId.APPOINTMENT: Template(
        "appointment letter",
        "The requested charge is tied to a letter of appointment.",
        HIRING,
    ),
    CueId.ONBOARDING: Template(
        "onboarding", "An up-front cost is linked to starting work.", HIRING
    ),
    CueId.POSITION: Template(
        "position", "The request links a payment to securing a position.", HIRING
    ),
    CueId.INTERNSHIP: Template(
        "internship", "A payment is linked to an internship.", HIRING
    ),
    CueId.TRAINEE: Template(
        "trainee", "A payment is linked to a trainee role.", HIRING
    ),
    CueId.APPRENTICE: Template(
        "apprenticeship",
        "The message links a required purchase to an apprenticeship.",
        HIRING,
    ),
    CueId.HIRING: Template("hiring", "Money is requested as part of hiring.", HIRING),
    CueId.WORK: Template(
        "work", "The payment appears to be a condition for work.", HIRING
    ),
    CueId.EARNING: Template(
        "earning", "The message asks for money before you can earn.", HIRING
    ),
    CueId.EARNINGS: Template(
        "earnings", "The request links a payment to access to earnings.", HIRING
    ),
    CueId.TASKS: Template(
        "tasks", "The request links a payment to paid tasks.", HIRING
    ),
    CueId.ROLE: Template("role", "A payment is linked to securing a role.", HIRING),
    CueId.BOND: Template(
        "bond", "A financial bond is being requested before work starts.", HIRING
    ),
    CueId.KIT: Template(
        "kit", "The message makes a kit purchase a condition for work.", HIRING
    ),
    CueId.PASS_ITEM: Template(
        "pass", "A pass purchase is presented as a condition for work.", HIRING
    ),
    CueId.PURCHASE_ITEM: Template(
        "purchase", "The sender requires a purchase before you can work.", HIRING
    ),
    CueId.BUY_ITEM: Template(
        "buy", "The sender requires a purchase before you can work.", HIRING
    ),
    CueId.MANDATORY: Template(
        "mandatory", "The charge is described as mandatory.", CHECK
    ),
    CueId.REQUIRED: Template(
        "required", "The charge is presented as a requirement.", CHECK
    ),
    CueId.MUST_PAY: Template(
        "must be paid", "The sender says payment is compulsory.", CHECK
    ),
    CueId.PAYING: Template(
        "paying", "The message makes a benefit depend on paying first.", CHECK
    ),
    CueId.ADD_FUNDS: Template(
        "add",
        "The sender asks you to add money before receiving a benefit.",
        PAYMENT_CHECK,
    ),
    CueId.PAYOUT: Template(
        "payout", "You are asked to pay before receiving a payout.", PAYMENT_CHECK
    ),
    CueId.RETURNS: Template(
        "returns", "A promise of returns is tied to an advance charge.", PAYMENT_CHECK
    ),
    CueId.PROCEEDS: Template(
        "proceeds", "A charge is tied to receiving proceeds.", PAYMENT_CHECK
    ),
    CueId.INVESTMENT: Template(
        "investment", "Money is requested to unlock investment proceeds.", PAYMENT_CHECK
    ),
    CueId.CASHBACK: Template(
        "cashback",
        "A promised credit is being used to request an outgoing payment.",
        PAYMENT_CHECK,
    ),
    CueId.REIMBURSE: Template(
        "reimbursement",
        "A reimbursement is tied to an outgoing payment.",
        PAYMENT_CHECK,
    ),
    CueId.COLLECT: Template(
        "collect request",
        "A collect request can authorize money leaving your account.",
        PAYMENT_CHECK,
    ),
    CueId.ACCEPT: Template(
        "accept", "The message prompts you to accept a money request.", PAYMENT_CHECK
    ),
    CueId.PAY_YOU: Template(
        "pay you",
        "The sender claims you will receive money for authorizing a payment.",
        PAYMENT_CHECK,
    ),
    CueId.RECEIVE: Template(
        "receive",
        "Receiving money is linked to approving an outgoing transaction.",
        PAYMENT_CHECK,
    ),
    CueId.UPI: Template(
        "upi", "The request involves a UPI transaction.", PAYMENT_CHECK
    ),
    CueId.PAIRING: Template(
        "pairing code", "A pairing code can grant access to a device.", SERVICE
    ),
    CueId.HINDI_SEND: Template(
        "भेजें", "The message asks you to send a private code.", CODE_CHECK
    ),
    CueId.HINDI_TELL: Template(
        "बताएं", "The message asks you to reveal a private code.", CODE_CHECK
    ),
    CueId.ADVANCE: Template("upfront", "You are asked to pay in advance.", CHECK),
    CueId.LOAN: Template("loan", "An advance charge is linked to a loan.", CHECK),
    CueId.GRANT: Template("grant", "An advance charge is linked to a grant.", CHECK),
    CueId.COMMISSION: Template(
        "commission", "A promised commission is linked to an advance payment.", CHECK
    ),
    CueId.WITHDRAW: Template(
        "withdraw", "Payment is presented as a condition for withdrawal.", CHECK
    ),
    CueId.ESCROW: Template(
        "escrow", "A payment is tied to releasing escrow funds.", CHECK
    ),
    CueId.PROTECT: Template(
        "protect", "A transfer is presented as a way to protect funds.", CARD
    ),
    CueId.SAFE_ACCOUNT: Template(
        "safe account",
        "The recipient account is described as protective without independent confirmation.",
        CARD,
    ),
    CueId.IDENTITY: Template(
        "identity", "Sensitive information is requested for an identity check.", SERVICE
    ),
    CueId.CARD_DETAILS: Template(
        "card details", "The message requests payment card details.", CARD
    ),
    CueId.CARD_NUMBER: Template(
        "card number", "The message requests a payment card number.", CARD
    ),
    CueId.SECURITY_CODE: Template(
        "security code", "A private security code is requested.", CODE_CHECK
    ),
    CueId.SECURITY_ANSWER: Template(
        "security answer", "An account recovery answer is requested.", SERVICE
    ),
    CueId.RECOVERY_KEY: Template(
        "recovery key", "A recovery key can give someone access.", SERVICE
    ),
    CueId.REDIRECT: Template(
        "redirect", "The sender requests a change in payment destination.", CHECK
    ),
    CueId.RECHARGE: Template("recharge", "The sender asks you to add funds.", CHECK),
    CueId.PREPAY: Template("prepay", "The sender asks for advance payment.", CHECK),
    CueId.TOP_UP: Template("top up", "The sender asks you to add funds.", CHECK),
    CueId.RELEASE: Template("release", "Payment is tied to releasing funds.", CHECK),
    CueId.PROCESSING: Template(
        "processing fee", "The sender requests a processing fee.", CHECK
    ),
    CueId.CVV: Template(
        "cvv", "The request involves the security value on a payment card.", CARD
    ),
    CueId.RECOVERY: Template(
        "recovery phrase", "Sharing a recovery phrase can give someone access.", SERVICE
    ),
    CueId.BACKUP: Template(
        "backup code", "A backup code can grant access to an account.", SERVICE
    ),
    CueId.CODES: Template(
        "codes", "The request involves sharing private codes.", SERVICE
    ),
    CueId.ACCESS: Template(
        "remote access",
        "Remote access can give another person control of a device.",
        SERVICE,
    ),
    CueId.SCREEN: Template(
        "screen", "The request may expose private on-screen information.", SERVICE
    ),
    CueId.CONTROL: Template(
        "remote control",
        "Giving control of a device could expose sensitive information.",
        SERVICE,
    ),
    CueId.APPROVE: Template(
        "approve",
        "The request asks you to approve a transaction or access attempt.",
        SERVICE,
    ),
    CueId.AUTHORIZE: Template(
        "authorize", "The message asks for authorization.", SERVICE
    ),
    CueId.SCAN: Template(
        "scan", "The request directs you to scan something to move money.", CHECK
    ),
    CueId.QR: Template(
        "qr", "A QR payment request needs independent verification.", CHECK
    ),
    CueId.REFUND: Template(
        "refund",
        "A promised refund is linked to a request for payment or approval.",
        CHECK,
    ),
    CueId.PERSONAL: Template(
        "personal", "Personal payment details are being used for a transaction.", CHECK
    ),
    CueId.PRIVATE: Template(
        "private", "The transaction uses private payment details.", CHECK
    ),
    CueId.WALLET: Template(
        "wallet", "The request involves moving funds through a wallet.", CHECK
    ),
    CueId.MOVE: Template("move", "The request involves moving funds.", CHECK),
    CueId.CASH: Template("cash", "The message requests cash.", CHECK),
    CueId.FUNDS: Template("funds", "The message requests movement of funds.", CHECK),
    CueId.MONEY: Template("money", "The request involves sending money.", CHECK),
    CueId.CHARGE: Template("charge", "The message asks you to cover a charge.", CHECK),
    CueId.FINE: Template("fine", "A fine is being used to demand payment.", CHECK),
    CueId.RECRUITER: Template("recruiter", "The message invokes a recruiter.", CAMPUS),
    CueId.OFFER: Template("offer", "An offer is linked to payment.", CAMPUS),
    CueId.COURIER: Template("courier", "The request refers to a courier.", RETAILER),
    CueId.SHIPPING: Template(
        "shipping", "A shipping request needs independent confirmation.", RETAILER
    ),
    CueId.OFFICER: Template("officer", "The message claims official authority.", CHECK),
    CueId.POLICE: Template("police", "The message invokes police authority.", CHECK),
    CueId.DIRECTOR: Template(
        "director", "The message invokes a director's authority.", DIRECTORY
    ),
    CueId.SUPPORT: Template(
        "support", "A support claim needs independent confirmation.", SERVICE
    ),
    CueId.NEW_NUMBER: Template(
        "new number", "A change of number makes the identity harder to confirm.", KNOWN
    ),
    CueId.IMPERSONATION: Template(
        "friend", "A personal relationship is being invoked.", KNOWN
    ),
    CueId.RELATIVE: Template("family", "A family connection is being invoked.", KNOWN),
    CueId.BYPASS: Template("bypass", "The sender asks to bypass normal checks.", CHECK),
    CueId.EXPOSE: Template(
        "expose", "The message threatens disclosure to obtain money.", CHECK
    ),
    CueId.DELETE: Template("deleted", "The message threatens deletion.", CHECK),
    CueId.DESTROY: Template("destroyed", "The message threatens destruction.", CHECK),
    CueId.FEES: Template("fees", "Payment of fees is requested.", CHECK),
    CueId.BANKING: Template("banking", "This request concerns banking access.", CARD),
    CueId.APP: Template("app", "The request concerns access to an app.", SERVICE),
    CueId.EMAIL: Template("email", "The request involves email access.", SERVICE),
    CueId.DEBIT: Template(
        "debit", "A debit can take money out of your account.", CHECK
    ),
    CueId.CREDIT: Template("credit", "A credit card detail is requested.", CARD),
    CueId.WARN: Template("arrested", "The message uses a threat of arrest.", CHECK),
    CueId.ALTERNATE: Template(
        "different account",
        "The sender redirects a payment to a different account.",
        CHECK,
    ),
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
        "otp", "The message asks you to disclose a one-time code.", CODE_CHECK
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
    CueId.LINK: Template(
        "link", "A supplied link can lead outside a trusted service.", CHECK
    ),
    CueId.LOGIN: Template("sign in", "The message directs you to sign in.", CHECK),
    CueId.PARCEL: Template(
        "parcel", "A delivery charge is associated with a parcel.", RETAILER
    ),
    CueId.PIN: Template("pin", "The sender requests a private PIN.", CARD),
    CueId.TOKEN: Template(
        "code", "The message asks you to disclose a code.", CODE_CHECK
    ),
    CueId.LOGIN_INFO: Template(
        "credentials", "The message requests private login details.", SERVICE
    ),
    CueId.PASS: Template("passcode", "The sender asks for a passcode.", SERVICE),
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
        "login", "A login request needs independent confirmation.", SERVICE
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
        rf"(?<!\S){re.escape(TEMPLATES[key].phrase)}(?=[.,!?;:।]?(?:\s|$))"
    )
