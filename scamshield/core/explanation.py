"""Compose analysis from selected, reviewed evidence only."""

from .cues import CONTEXT
from .cues import CueId as C

PROMOTIONS = {
    C.VALID_FOR,
    C.REMAINING,
    C.LIMITED,
    C.LAST,
    C.FEW,
    C.LIMITED_TIME,
    C.TODAY_ONLY,
    C.SIRF,
    C.DISCOUNT,
    C.SALE,
}
INVESTMENTS = {
    C.INVESTMENT,
    C.RETURNS,
    C.GUARANTEED,
    C.RISK_FREE,
    C.INVEST,
    C.FUND_OFFER,
}
JOBS = {
    C.JOB,
    C.JOB_FEE,
    C.RECRUIT,
    C.EMPLOYMENT,
    C.HIRED,
    C.SHORTLIST,
    C.INTERNSHIP,
    C.ONBOARDING,
    C.PLACEMENT,
    C.JOINING,
    C.NAUKRI,
    C.APPOINTMENT,
    C.HIRING,
    C.VACANCY,
    C.APPRENTICE,
    C.POSITION,
    C.TRAINEE,
    C.ROLE,
}
ROLES = {
    C.CEO,
    C.MANAGER,
    C.BOSS,
    C.SUPERVISOR,
    C.DIRECTOR,
    C.OFFICER,
    C.POLICE,
    C.NEW_NUMBER,
    C.IMPERSONATION,
    C.RELATIVE,
}
DESTINATIONS = {
    C.LINK,
    C.SHOP,
    C.TAP,
    C.CLICK,
    C.LOGIN,
    C.LOG_IN,
    C.FOLLOW,
    C.VISIT,
    C.OPEN,
    C.CONTACT,
}
PRESSURE = {
    C.ENDS_IN,
    C.ENDS_TODAY,
    C.VALID_FOR,
    C.MINS,
    C.ACT_NOW,
    C.ASAP,
    C.URGENT,
    C.URGENTLY,
    C.MINUTES,
    C.HURRY,
    C.IMMEDIATE,
    C.NOW,
    C.TONIGHT,
    C.MIDNIGHT,
    C.ABHI,
    C.QUICK,
    C.EXPIRES,
    C.TODAY_ONLY,
    C.SIRF,
    C.LIMITED_TIME,
    C.LAST,
}
ACCESS = {
    C.OTP,
    C.SECRET,
    C.CVV,
    C.PIN,
    C.PASS,
    C.LOGIN_INFO,
    C.TOKEN,
    C.CODE,
    C.PASSWORD,
    C.DIGITS,
    C.SIGN_CODE,
    C.SECURITY_CODE,
    C.BACKUP,
    C.PAIRING,
    C.RECOVERY,
    C.RECOVERY_KEY,
    C.CARD_DETAILS,
    C.CARD_NUMBER,
    C.SECURITY_ANSWER,
    C.CODES,
}
BANKING = {
    C.KYC,
    C.ACCOUNT_LINK,
    C.BANKING,
    C.BANK,
    C.ACCOUNT,
    C.LOCKED,
    C.BAND,
    C.RESTRICTED,
}


def _strong(cues: set[C]) -> str:
    if cues & {C.SCREEN, C.ACCESS, C.CONTROL}:
        return "Giving someone screen or device access could expose private information or let them act for you."
    if cues & ACCESS:
        if cues & {
            C.OTP,
            C.CODE,
            C.TOKEN,
            C.DIGITS,
            C.SIGN_CODE,
            C.SECURITY_CODE,
            C.CODES,
            C.PAIRING,
        }:
            return "The request for a private code could let someone else confirm a sign-in or transaction."
        return "The request for private access details could let someone take control of an account or use a card."
    if cues & {C.APPROVE, C.AUTHORIZE, C.ACCEPT, C.SCAN}:
        if cues & {
            C.REFUND,
            C.COLLECT,
            C.CASHBACK,
            C.RECEIVE,
            C.REIMBURSE,
            C.PAY_YOU,
            C.QR,
        }:
            return "The message connects a promised credit with a payment action that could take money out of your account."
        return "Approving an unexpected sign-in could grant someone else access."
    if cues & JOBS:
        return "The message ties a cost to getting work or progressing through hiring. Paying first could leave you out of pocket."
    if cues & {
        C.RESTORE,
        C.REACTIVATE,
        C.UPDATE,
        C.VERIFY,
        C.LOGIN,
        C.LOG_IN,
    } and cues & {
        C.KYC,
        C.ACCOUNT_LINK,
        C.LOCKED,
        C.RESTRICTED,
        C.BAND,
        C.BLOCK,
        C.SUSPEND,
        C.FROZEN,
    }:
        return "A threatened loss of access steers you to a supplied destination for account verification. It could collect sensitive details."
    if cues & {C.SAFE_ACCOUNT, C.PROTECT, C.PRIVATE, C.PERSONAL, C.ALTERNATE}:
        return "The request directs funds to another account. An unverified change of destination can divert your money."
    if cues & {C.SKIP, C.BYPASS}:
        return "The sender asks for a payment outside normal approval checks. Skipping those checks could divert funds to an unauthorized recipient."
    if cues & ROLES:
        return "The message invokes a familiar role or relationship to request money. Acting on that claim could send funds to an impostor."
    if cues & {C.INVESTMENT, C.RETURNS}:
        return "An advance cost is tied to investment proceeds. You could lose the payment without receiving the promised funds."
    if cues & {
        C.PRIZE,
        C.WIN,
        C.LOTTERY,
        C.REWARD,
        C.BONUS,
        C.REFUND,
        C.WITHDRAW,
        C.EARNINGS,
        C.CASHBACK,
        C.COMMISSION,
        C.GRANT,
        C.LOAN,
        C.PAYOUT,
    }:
        return "The message links an upfront payment to a promised benefit. The payment could be lost even if the benefit never arrives."
    if cues & {
        C.BLOCK,
        C.SUSPEND,
        C.FROZEN,
        C.THREAT,
        C.DELETE,
        C.ARREST,
        C.PENALTY,
        C.LOSE,
    }:
        return "A threatened consequence creates pressure to pay. Acting before you confirm the demand could cost you money."
    return "The payment request includes warning signs that could put your money at risk. The recipient and purpose need independent confirmation."


def summary(ids: tuple[C, ...], high: bool) -> str:
    if ids and ids[0] in CONTEXT:
        return CONTEXT[ids[0]].explanation
    cues = set(ids)
    if not cues:
        return "There is too little evidence to identify a risky request. Check what action is expected, who requested it and whether you initiated the exchange."
    if high:
        extra = " Time pressure can discourage checks." if cues & PRESSURE else ""
        return _strong(cues) + extra
    if cues & PROMOTIONS:
        pressure = (
            "The offer includes time pressure that may discourage checks."
            if cues & PRESSURE
            else "A sales incentive or limited availability can press you to act."
        )
        if cues & DESTINATIONS:
            return (
                pressure
                + " The suggested destination is unverified. These cues alone cannot establish fraud."
            )
        return pressure + " The terms and source still need confirmation."
    if cues & INVESTMENTS:
        return "The investment pitch downplays risk. The text cannot establish the provider’s credentials or the promised outcome."
    if cues & {C.PARCEL, C.DELIVERY, C.SHIPPING, C.COURIER}:
        return "The message links a delivery to a charge. The text cannot confirm the order or whether the fee is due."
    if cues & ROLES:
        return "The message invokes a role or relationship that could influence your decision. The claimed connection needs confirmation."
    if cues & DESTINATIONS:
        if cues & PRESSURE:
            return "The message urges quick action at an unverified destination. Time pressure can make it harder to check where you are going."
        return "The message directs you to a destination whose ownership cannot be established from the text."
    if cues & {
        C.PAY,
        C.PAYMENT,
        C.PAY_NOW,
        C.PAY_FEE,
        C.FEE,
        C.TRANSFER,
        C.WIRE,
        C.DEPOSIT,
        C.CHARGE,
    }:
        return "The message concerns a payment or charge. The text alone cannot confirm who would receive the money or whether it is due."
    if cues & PRESSURE:
        return "Time pressure can discourage checks. A deadline alone gives too little evidence to establish a deceptive request."
    if cues & BANKING:
        return "The message raises an account issue. The text cannot confirm the status of your account or the authority behind the request."
    return "The highlighted wording calls for caution. The requested action and its purpose need more context before you act."
