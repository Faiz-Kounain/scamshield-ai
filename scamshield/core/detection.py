"""Deterministic contextual rules over masked clauses, shared by HTTP and Silver."""

import re
from collections.abc import Iterator
from typing import NamedTuple, Protocol

from .conditions import financial_condition, incidental_cost
from .context import relate
from .contracts import (
    AnalysisRequest,
    AnalysisResult,
    RiskBand,
    Tactic,
    analyze_request,
)
from .cues import RULES_VERSION, TEMPLATES, CueId, evidence_pattern
from .signals import scope


# Ordered groups also define the single primary tactic for analytics.
class Decision(NamedTuple):
    band: RiskBand
    tactic: Tactic
    cue_ids: tuple[CueId, ...]
    excerpts: tuple[str, ...] = ()


_QUOTES = re.compile(r"""“[^”]*”|"[^"]*"|(?<!\w)'[^']*'(?!\w)|‘[^’]*’""")
_BOUNDARY = re.compile(r"[.!?;\n]+|,\s*|\b(?:but|however|instead|then|and)\b")
_WARNING = re.compile(
    r"\b(?:mat(?= (?:bhejo|batao|karo|do|share|dena))|nahi|nahin|never|not|no need to|avoid|don['’]?t|won['’]?t|cannot|can['’]?t|"
    r"beware|warning|scam example|fraud alert|scammers?|fraudsters?|"
    r"no legitimate|no bank|no company|no employer|no recruiter|should refuse|is a scam|is fraudulent|refuse to|no one|"
    r"no (?:upfront |registration |processing |joining )?(?:payment|fees?|charge|purchase|bond|deposit)|would never)\b"
)
_REQUEST = re.compile(
    r"\b(?:send|share|give|provide|tell|forward|reveal|disclose|confirm|supply|send over|type|tell me|hand over|"
    r"reply(?: with)?|text|message|read(?: out| back)?|enter|submit|paste|dictate|"
    r"upload|post|provide us with|what(?:'s| is)|i need)"
    r" (?:(?:the |our )?(?:agent|operator|courier|technician|representative|caller|driver) |me |us |to me |to us )?"
    r"(?:all |both )?(?:the |your |my |this |a |an |our |their )?"
    r"(?:(?:bank|account|login|upi|atm|email|verification|one[- ]time|security|access|debit card|credit card|"
    r"temporary|reset|authentication|authenticator|sms|mail|online|banking|card|recovery|backup|new|current|app|portal|user|device|cloud|pairing) ){0,3}"
    r"(otp|code|codes|password|pin|credentials|passcode|cvv|recovery phrase|recovery key|security answer|card details|card number)\b"
)
_SECRETS = {
    "otp": CueId.OTP,
    "password": CueId.SECRET,
    "code": CueId.TOKEN,
    "pin": CueId.PIN,
    "credentials": CueId.LOGIN_INFO,
    "passcode": CueId.PASS,
    "codes": CueId.CODES,
    "cvv": CueId.CVV,
    "recovery phrase": CueId.RECOVERY,
    "recovery key": CueId.RECOVERY_KEY,
    "security answer": CueId.SECURITY_ANSWER,
    "card details": CueId.CARD_DETAILS,
    "card number": CueId.CARD_NUMBER,
}
_INDIRECT = re.compile(
    r"\b(otp|cvv|pin|password|passcode|credentials|recovery key|security answer|card details|card number)"
    r" (?:is |are |will be |must be )?(?:needed|required|requested|sent|provided|shared)\b"
)
_UNTRUSTED_CHANNEL = re.compile(
    r"\[url\]|\b(?:via (?:chat|email|text|sms)|by (?:chat|email|sms|phone)|in (?:this |the )?(?:reply|chat)|"
    r"to (?:our|the) agent|to (?:me|us)|reply here|on (?:this|the) link)\b"
)
_CHANNEL_DISCLOSURE = re.compile(
    r"\b(?:send|share|paste|text|forward|submit|reply with)\b (?:your|the)(?: [\w-]+){0,3}"
    r" (password|passcode|otp|pin|cvv|credentials)\b"
)
_PUBLIC_MATERIAL = re.compile(
    r" (?:policy|rules|reset (?:link|email|instructions|guide|page)|instructions|guidelines|requirements|"
    r"manager|training|format|template|of conduct|of practice|of ethics|screen|form|field|settings|example|"
    r"security|test|strength|checker|expiration|expiry|protection|recovery instructions)\b"
)
# Allow short service descriptions only inside an explicit disclosure request.
# A channel noun (e.g. "email password expired") is not itself a request.
_TRANSMIT = re.compile(
    r"\b(?:send|share|relay|pass|forward|email|message|text|dm|upload|post|show|"
    r"attach|submit|recite|read back|paste|hand over|give) "
    r"(?:(?:to )?(?:me|us|(?:the |our )?(?:admin|administrator|agent|operator|"
    r"technician|moderator|representative|assistant|help desk)) )?"
    r"(?:(?:a |an |the )?(?P<image>screenshot|photo|image) of )?"
    r"(?:your|the|my|our|their) "
    r"(?:(?!(?:and|or|without|about|on|for|with|to|reset|policy|instructions|redacted|masked)\b)[\w-]+ ){0,3}"
    r"(?P<secret>password|passcode|pin|otp|cvv|credentials|recovery phrase|recovery key|"
    r"security answer|(?:authentication|authenticator|verification|login|backup|one-time) codes?)\b"
)
_PAY = re.compile(
    r"\b(?:pay(?! (?:attention|respects|day)\b)|transfer|send|wire|remit|buy|purchase|move|forward|route|deposit|redirect|recharge|prepay|top up|"
    r"requires?|make|submit)\b"
    r"(?: [\w₹$'-]+){0,5} (?:fees?|deposit|payment|money|funds|cash|gift cards?|"
    r"balance|savings|wallet|charge|fine|invoice|premium|dues|rent|tax|bill|salary|earnings|pension|"
    r"rupees|inr|rs|[\u20b9$] ?\d+|\d+|[₹$]?\[redacted\])(?=\W|$)|"
    r"\bpay (?:now|immediately|up|upfront|today|online|here|or|me|us|to claim|to unlock|to secure|for the job|for an interview|in secret)\b"
)
_ADVANCE_BENEFIT = re.compile(
    r"\b(?:loan|grant|commission|escrow|withdraw|withdrawal|cashback|refund|scholarship|earnings|payout)\b"
)
_ADVANCE_TERMS = re.compile(
    r"\b(?:upfront|in advance|processing fee|release|unlock|to (?:receive|claim|withdraw)|before (?:we|you)|prepay)\b"
)
_SECRECY = re.compile(
    r"\b(?:secret|secretly|confidential|quiet|discreet|between us|don't tell|do not tell)\b"
)
_THREAT = re.compile(
    r"\b(?:blocked|suspended|disconnected|closed|freeze|frozen|arrested|lose|terminated|penalty|legal action|arrest|block|suspend|deleted|destroyed|expose)\b"
)
_ROLE = re.compile(
    r"\b(?:i am|i'm|this is|from|on behalf of|as|your) (?:the |your )?"
    r"(?:local |finance |hr |customer |police )?(supervisor|manager|boss|ceo|bank|director|police|officer|support|recruiter|courier|friend|family)\b|"
    r"\b(?:new number|(?:police|officer|support|director|courier) (?:speaking|here))\b"
)
_ROLES = (
    CueId.SUPERVISOR,
    CueId.MANAGER,
    CueId.BOSS,
    CueId.CEO,
    CueId.BANK,
    CueId.DIRECTOR,
    CueId.OFFICER,
    CueId.POLICE,
    CueId.SUPPORT,
    CueId.RECRUITER,
    CueId.COURIER,
    CueId.NEW_NUMBER,
    CueId.IMPERSONATION,
    CueId.RELATIVE,
)
_EDUCATION = re.compile(
    r"\b(?:quiz(?=\s*:)|training example|security training|security lesson|practice question|scam awareness|"
    r"should (?:i|we|you)|would you ever|why (?:would|should)|is it (?:safe|okay|ok) to|"
    r"how to (?:spot|avoid|recognize|recognise))\b"
)
_JOB = re.compile(
    r"\b(?:interview|job|hired|recruitment|recruiter|job offer|employment offer)\b"
)
_SHIPPING = re.compile(r"\b(?:parcel|delivery|shipping|courier)\b")
_PERSONAL = re.compile(
    r"\b(?:personal|private) (?:bank )?(?:account|wallet|upi|number|address)\b"
)
_SENSITIVE = re.compile(
    r"\b(?:allow|enable|install|give|grant|start|share|turn on)\b.{0,35}\b"
    r"(?:remote (?:access|control)|screen sharing|your screen)\b"
)
_APPROVAL = re.compile(r"\b(?:approve|authorize)\b")
_REFUND = re.compile(
    r"\b(?:refund|cashback|reimbursement|receive (?:a |your |the )?(?:money|payment|funds))\b"
)
_CONFIDENTIAL = re.compile(
    r"\b(?:keep (?:it|this|the payment) (?:a )?(?:secret|quiet|confidential)|in secret|secretly|"
    r"(?:do not|don't) (?:tell|call|inform|contact)|between us|be discreet|bypass|skip approval)\b"
)
_PAYMENT_NOTICE = re.compile(
    r"\b(?:payment received|already paid|fee paid|payment confirmation|payment receipt|"
    r"proof of payment|copy of (?:the |your )?(?:invoice|bill|payment))\b"
)
_LINK = re.compile(
    r"\b(?:click|tap|visit|open|follow|log in|sign in|verify|use|update)\b.{0,48}(?:\blink\b|https?://|www\.|\[url\])"
)
_PRESSURE = re.compile(
    r"\b(?:urgent|urgently|immediately|asap|right now|act now|hurry|within \d+ (?:minutes?|mins))\b"
)


# Prefer longer reviewed evidence over one-word excerpts.
_PAYMENT_CUES = (
    CueId.REDIRECT,
    CueId.RECHARGE,
    CueId.PREPAY,
    CueId.TOP_UP,
    CueId.DEPOSIT,
    CueId.GIFT,
    CueId.PAY_NOW,
    CueId.PAY_FEE,
    CueId.PAY,
    CueId.FEE,
    CueId.PAYMENT,
    CueId.TRANSFER,
    CueId.CARDS,
    CueId.BUY,
    CueId.SEND_FUNDS,
    CueId.DEPOSIT_NOUN,
    CueId.CARD,
    CueId.WIRE,
    CueId.REMIT,
    CueId.REQUIRES,
    CueId.REQUIRE,
    CueId.PAYMENT_REQUEST,
    CueId.PURCHASE,
    CueId.SUBMIT,
    CueId.MOVE,
    CueId.WALLET,
    CueId.FINE,
    CueId.FEES,
    CueId.CASH,
    CueId.FUNDS,
    CueId.MONEY,
    CueId.CHARGE,
)
_THREAT_CUES = (
    CueId.THREAT,
    CueId.BLOCK,
    CueId.SUSPEND,
    CueId.FREEZE,
    CueId.CLOSE,
    CueId.FROZEN,
    CueId.LOSE,
    CueId.ARREST,
    CueId.ACTION,
    CueId.BLOCKED,
    CueId.DECLINE,
    CueId.PENALTY,
    CueId.DELETE,
    CueId.DESTROY,
    CueId.EXPOSE,
    CueId.WARN,
    CueId.END,
    CueId.ACCOUNT,
)
_DESTINATION_CUES = (
    CueId.LINK,
    CueId.CLICK,
    CueId.LOGIN,
    CueId.LOG_IN,
    CueId.VISIT,
    CueId.OPEN,
    CueId.TAP,
    CueId.VERIFY,
    CueId.FOLLOW,
    CueId.USE,
    CueId.UPDATE,
    CueId.LOGIN_NOUN,
    CueId.CONTACT,
)


def _positive_segments(text: str) -> list[str]:
    """Keep conjunctions under a warning until a new independent clause."""
    segments: list[str] = []
    for sentence in re.split(
        r"[.!?;\n]+|\b(?:but|however|instead)\b", _QUOTES.sub(" ", text)
    ):
        start = len(segments)
        if _EDUCATION.search(sentence):
            segments.append("")
            continue
        for part in _BOUNDARY.split(sentence):
            part = part.strip()
            if not part:
                continue
            secrecy = re.match(
                r"(?:keep (?:it|this|the payment)|(?:do not|don't) tell (?:anyone|anybody|others)|be discreet)\b",
                part,
            )
            if (
                _WARNING.search(part) and not secrecy and not _CONFIDENTIAL.match(part)
            ) or re.search(
                r"\b(?:example|sample|scam message|fake message|ignore this|fraudulent message)\s*:",
                part,
            ):
                segments.append("")
                break
            if secrecy and len(segments) > start:
                segments[-1] += " and " + part
            else:
                segments.append(part)
    return segments


def _local_entry(clause: str, request: re.Match[str]) -> bool:
    """Distinguish using a secret locally from disclosing it to a recipient."""
    return bool(
        request[0].startswith(("enter ", "type ", "confirm "))
        and re.search(
            r"\b(?:your own|official|trusted|bookmarked|on your device|at the atm)\b",
            clause,
        )
        and not re.search(r"\[url\]|\b(?:send|share|reply|here|chat|link)\b", clause)
    )


def _requests(clause: str) -> Iterator[re.Match[str]]:
    for request in _REQUEST.finditer(clause):
        if _local_entry(clause, request):
            continue
        if _PUBLIC_MATERIAL.match(clause[request.end() :]):
            continue
        yield request


class _Cite(Protocol):
    def __call__(self, tactic: Tactic, clause: str, *choices: CueId) -> bool: ...


def _payment_risk(clause: str, context: str, following: str, cite: _Cite) -> bool:
    """A payment must have its own supporting cue before it can escalate."""
    high_payment = False
    threat = _THREAT.search(clause)
    payment = _PAY.search(clause)
    if payment and _PAYMENT_NOTICE.search(clause):
        payment = None
    if payment and cite(Tactic.PAYMENT, payment[0], *_PAYMENT_CUES):
        # Adjacent offers require a conditional link in financial_condition.
        # Here a role and an up-front charge must share one clause.
        job_context = (
            not incidental_cost(clause)
            and _JOB.search(clause)
            and re.search(
                r"\b(?:fee|fees|deposit|registration|advance|joining|upfront|processing)\b",
                clause,
            )
        )
        if job_context or (
            not incidental_cost(clause)
            and re.search(
                r"\b(?:interview|job|prize|winnings|lottery|recruitment|reward|hired)\b",
                clause,
            )
            and re.search(
                r"\b(?:to|for|before|unlock|claim|secure|advance|registration|processing|requires?|must|deposit)\b",
                clause,
            )
        ):
            high_payment |= cite(
                Tactic.PAYMENT,
                clause,
                CueId.JOB,
                CueId.JOB_FEE,
                CueId.PRIZE,
                CueId.WIN,
                CueId.HIRED,
                CueId.RECRUIT,
                CueId.REWARD,
                CueId.LOTTERY,
                CueId.RECRUITER,
                CueId.OFFER,
            )
        elif _SHIPPING.search(context):
            cite(
                Tactic.PAYMENT,
                context,
                CueId.PARCEL,
                CueId.DELIVERY,
                CueId.SHIPPING,
                CueId.COURIER,
            )
        if (
            _PERSONAL.search(clause)
            and re.search(r"\b(?:to|into|via|using)\b", clause)
            and not re.search(r"\b(?:your|my own) (?:personal|private)\b", clause)
        ):
            high_payment |= cite(Tactic.PAYMENT, clause, CueId.PRIVATE, CueId.PERSONAL)
        if re.search(r"\b(?:to|into) (?:a |this )?different account\b", clause):
            high_payment |= cite(Tactic.PAYMENT, clause, CueId.ALTERNATE)
        if _ADVANCE_BENEFIT.search(context) and _ADVANCE_TERMS.search(clause):
            high_payment |= cite(
                Tactic.PAYMENT,
                context,
                CueId.LOAN,
                CueId.GRANT,
                CueId.COMMISSION,
                CueId.WITHDRAW,
                CueId.ESCROW,
                CueId.REFUND,
                CueId.ADVANCE,
                CueId.RELEASE,
                CueId.PROCESSING,
            )
        if re.search(r"\b(?:move|wire|transfer|send)\b", payment[0]) and re.search(
            r"\b(?:safe account|to protect (?:your |the )?(?:money|funds|balance|savings|account))\b",
            clause,
        ):
            high_payment |= cite(
                Tactic.PAYMENT, clause, CueId.SAFE_ACCOUNT, CueId.PROTECT
            )
        if _REFUND.search(context) and re.search(
            r"\b(?:unlock|claim|release|obtain|receive|processing fee)\b", clause
        ):
            high_payment |= cite(Tactic.PAYMENT, context, CueId.REFUND)
        if (
            _ROLE.search(context)
            and not incidental_cost(clause)
            and (
                _PRESSURE.search(clause)
                or re.search(r"\b(?:emergency|gift cards?|fine)\b", clause)
            )
        ):
            high_payment |= cite(Tactic.IMPERSONATION, context, *_ROLES)
        if re.match(r"^(?:or |otherwise |else )", following) and _THREAT.search(
            following
        ):
            high_payment |= cite(Tactic.PRESSURE, following, *_THREAT_CUES)
        if _CONFIDENTIAL.match(following):
            high_payment |= cite(
                Tactic.PRESSURE,
                following,
                CueId.TELL,
                CueId.SECRETLY,
                CueId.CONFIDENTIAL,
                CueId.QUIET,
                CueId.BYPASS,
                CueId.DISCREET,
                CueId.SKIP,
            )
        if _CONFIDENTIAL.search(clause) or threat:
            high_payment = True
    elif re.search(r"\b(?:payment|fee)\b", clause):
        cite(Tactic.PAYMENT, clause, CueId.PAYMENT, CueId.FEE)
    return high_payment


def _access_risk(clause: str, context: str, cite: _Cite) -> None:
    """Collect explicit disclosure cues, including a request referring back to a secret."""
    spoken = re.search(
        r"\b(?:read (?:me|us|out)|tell (?:me|us)|send (?:me|us)) (?:the )?"
        r"(?:(?:four|six|eight|\d) )?digits (?:on|in|from) (?:the |your )?authenticator\b",
        clause,
    )
    if spoken and cite(Tactic.DISCLOSURE, spoken[0], CueId.DIGITS):
        cite(Tactic.DISCLOSURE, spoken[0], CueId.AUTHENTICATOR)
    for relay in re.finditer(
        r"\b(?:pass along|relay|forward|send|read out|give me) (?:the |your )?"
        r"(sign-in code|verification code|login code|otp|pin|passcode|password)\b",
        clause,
    ):
        if _PUBLIC_MATERIAL.match(clause[relay.end() :]):
            continue
        if cite(
            Tactic.DISCLOSURE,
            relay[0],
            CueId.SIGN_CODE,
            CueId.TOKEN,
            CueId.OTP,
            CueId.PIN,
            CueId.PASS,
            CueId.SECRET,
        ):
            cite(Tactic.DISCLOSURE, relay[0], CueId.ALONG)
    for request in _TRANSMIT.finditer(clause):
        if _PUBLIC_MATERIAL.match(clause[request.end() :]):
            continue
        secret = request["secret"]
        if secret.endswith((" code", " codes")):
            secret = secret.split()[-1]
        if cite(Tactic.DISCLOSURE, request[0], _SECRETS[secret]) and request["image"]:
            cite(
                Tactic.DISCLOSURE,
                request["image"],
                CueId.SCREENSHOT,
                CueId.PHOTO,
                CueId.IMAGE,
            )
    if _UNTRUSTED_CHANNEL.search(clause):
        if (
            direct := _CHANNEL_DISCLOSURE.search(clause)
        ) and not _PUBLIC_MATERIAL.match(clause[direct.end() :]):
            cite(Tactic.DISCLOSURE, direct[0], _SECRETS[direct[1]])
        if indirect := _INDIRECT.search(clause):
            cite(Tactic.DISCLOSURE, indirect[0], _SECRETS[indirect[1]])
        if re.search(
            r"\b(?:log in|sign in|verify|authenticate)\b.{0,56}\b(?:password|credentials|passcode|pin)\b",
            clause,
        ):
            cite(
                Tactic.DISCLOSURE,
                clause,
                CueId.SECRET,
                CueId.LOGIN_INFO,
                CueId.PASS,
                CueId.PIN,
            )
    if _SENSITIVE.search(clause):
        if re.search(r"\bremote (?:access|control)\b", clause):
            cite(Tactic.DISCLOSURE, clause, CueId.ACCESS, CueId.CONTROL)
        elif re.search(
            r"\b(?:bank|banking|wallet|otp|payment|pin|password|account)\b", context
        ):
            cite(Tactic.DISCLOSURE, clause, CueId.SCREEN)
    if (
        _APPROVAL.search(clause)
        and re.search(r"\b(?:login|sign in|sign-in|authentication)\b", context)
        and re.search(
            r"\b(?:unsolicited|unrequested|unexpected|unknown|wasn't you|didn't request)\b",
            context,
        )
    ):
        cite(Tactic.DISCLOSURE, clause, CueId.APPROVE, CueId.AUTHORIZE)
    if re.search(
        r"\b(?:send|share|forward|text|give|read) (?:it|that) (?:to|with|by|via|in)\b",
        clause,
    ) and (
        secret := re.search(
            r"\b(?:need|needs|require|requires|confirm|verify)\b.{0,36}\b(password|otp|pin|cvv|passcode|credentials)\b",
            context,
        )
    ):
        cite(Tactic.DISCLOSURE, secret[0], _SECRETS[secret[1]])
    # Require an explicit recipient and request, and respect local negation.
    if not re.search(r"नहीं|मत |कभी|न भेज|न बता", clause) and re.search(
        r"\b(?:otp|pin|cvv)\b.{0,22}(?:मुझे|हमें|हमको|मुझको) +(भेजें|बताएं)(?=\s|$|।)", clause
    ):
        cite(Tactic.DISCLOSURE, clause, CueId.OTP, CueId.PIN, CueId.CVV)
        cite(Tactic.DISCLOSURE, clause, CueId.HINDI_SEND, CueId.HINDI_TELL)
    for request in _requests(clause):
        disclosed = cite(
            Tactic.DISCLOSURE,
            request[0],
            CueId.CODE,
            CueId.PASSWORD,
            CueId.BACKUP,
            CueId.SECURITY_CODE,
            CueId.PAIRING,
            _SECRETS[request[1]],
        )
        if disclosed:
            cite(
                Tactic.DISCLOSURE,
                request[0],
                CueId.BANKING,
                CueId.BANK,
                CueId.CREDIT,
                CueId.EMAIL,
                CueId.LOGIN_NOUN,
                CueId.APP,
            )
            cite(Tactic.OTHER, clause, CueId.IDENTITY)


_OFFER_CUES = (
    CueId.LIMITED,
    CueId.LAST,
    CueId.FEW,
    CueId.LIMITED_TIME,
    CueId.TODAY_ONLY,
    CueId.SIRF,
    CueId.DISCOUNT,
    CueId.SALE,
)
_DEADLINES = (CueId.TONIGHT, CueId.MIDNIGHT, CueId.EXPIRES, CueId.QUICK, CueId.ABHI)
_ACCOUNT_LOSS = (
    CueId.LOCKED,
    CueId.RESTRICTED,
    CueId.BAND,
    CueId.BLOCK,
    CueId.FROZEN,
    CueId.SUSPEND,
    CueId.BLOCKED,
    CueId.DECLINE,
    CueId.FREEZE,
)
_ACCOUNT_ACTION = (
    CueId.RESTORE,
    CueId.REACTIVATE,
    CueId.UPDATE,
    CueId.VERIFY,
    CueId.LOG_IN,
    CueId.LOGIN,
)
_HINGLISH_SECRET = re.compile(
    r"\b(otp|pin|cvv|password|passcode)\b (?:mujhe |humein |hame |jaldi |abhi |yahan |please ){0,3}"
    r"(bhejo|batao|share karo)\b"
)


def _contextual_risk(clause: str, previous: str, cite: _Cite) -> bool:
    """Escalate a linked account threat or hiring cost. Pressure alone stays weak."""
    if re.search(
        r"\bonly \d{1,3} (?:items? |seats? |spots? |tickets? )?left\b", clause
    ):
        cite(Tactic.PRESSURE, clause, CueId.REMAINING)
    if re.search(
        r"\b(?:valid for|ends in) (?:only )?\d{1,2} (?:mins?|minutes?|hours?|hrs?)\b",
        clause,
    ):
        cite(Tactic.PRESSURE, clause, CueId.ENDS_IN, CueId.VALID_FOR)
    cite(Tactic.PRESSURE, clause, CueId.ACT_NOW, CueId.ENDS_TODAY, *_DEADLINES)
    cite(Tactic.PRESSURE, clause, *_OFFER_CUES)
    if re.search(r"\b(?:invest|investment|trading|returns)\b", clause) and cite(
        Tactic.OTHER, clause, CueId.GUARANTEED, CueId.RISK_FREE
    ):
        cite(Tactic.OTHER, clause, CueId.INVEST, CueId.FUND_OFFER)
    disclosure = _HINGLISH_SECRET.search(clause)
    if disclosure and cite(Tactic.DISCLOSURE, disclosure[0], _SECRETS[disclosure[1]]):
        cite(
            Tactic.DISCLOSURE,
            disclosure[0],
            CueId.BHEJO,
            CueId.TELL_HI,
            CueId.SHARE_HI,
        )

    hiring_fee = re.search(
        r"\b(?:job|interview|joining letter|placement|internship|naukri)\b.{0,40}"
        r"\b(?:ke liye|tabhi|pehle|pahle)\b.{0,35}\b(?:fee|fees|deposit)\b "
        r"(?:jama karo|bhejo|pay karo)\b",
        clause,
    )
    if (
        hiring_fee
        and not incidental_cost(clause)
        and cite(
            Tactic.PAYMENT, hiring_fee[0], CueId.FEE, CueId.FEES, CueId.DEPOSIT_NOUN
        )
        and cite(
            Tactic.PAYMENT,
            hiring_fee[0],
            CueId.NAUKRI,
            CueId.JOB_FEE,
            CueId.JOB,
            CueId.JOINING,
            CueId.PLACEMENT,
            CueId.INTERNSHIP,
        )
    ):
        cite(Tactic.PAYMENT, clause, CueId.JAMA, CueId.BHEJO, CueId.FIRST_HI)
        return True

    if re.search(r"\b(?:bank|account|kyc)\b", clause):
        cite(Tactic.PRESSURE, clause, CueId.LOCKED, CueId.RESTRICTED, CueId.BAND)
    if not re.search(r"\blink\b|\[url\]", clause):
        return False
    cite(Tactic.OTHER, clause, CueId.LINK, CueId.SHOP, *_DESTINATION_CUES)
    # Carry a preceding restriction only into a matching access request.
    context = f"{previous} {clause}"
    if not re.search(r"\b(?:bank|account|kyc|banking)\b", context):
        return False
    if re.search(
        r"\b(?:learn|help article|tutorial|status page|tips|guide|instructions|password manager|library account|account settings)\b",
        clause,
    ):
        return False
    if not re.search(r"\b(?:kyc|bank|banking|account)\b", clause) and not re.search(
        r"\b(?:restore|reactivate|verify|update) (?:your )?access\b", clause
    ):
        return False
    if not re.search(
        r"\b(?:restore|reactivate|update|verify) (?:the |your |my )?(?:bank |banking )?"
        r"(?:account|kyc|access|identity|details|documents|profile)\b|"
        r"\bkyc (?:update|verify) (?:karo|karein)\b|\b(?:sign|log) in\b",
        clause,
    ):
        return False
    if not cite(Tactic.OTHER, clause, *_ACCOUNT_ACTION):
        return False
    if not cite(Tactic.PRESSURE, context, *_ACCOUNT_LOSS):
        return False
    return cite(Tactic.OTHER, context, CueId.KYC, CueId.ACCOUNT_LINK, CueId.BANKING)


def _direct(masked_text: str, original: str) -> Decision:
    source = " ".join(original.lower().split())
    text = " ".join(masked_text.lower().replace("’", "'").split())
    # Treat destinations and markup as opaque. They cannot supply evidence.
    text = re.sub(r"https?://\S+|www\.\S+", "[url]", text)
    text = re.sub(r"<[^>]*>", "[markup]", text)
    text = text.replace("[code]", "[redacted]")
    groups: dict[Tactic, list[CueId]] = {t: [] for t in Tactic}
    high_payment = False
    contextual_high = False

    def cite(tactic: Tactic, clause: str, *choices: CueId) -> bool:
        for key in choices:
            if (
                evidence_pattern(key).search(source)
                and evidence_pattern(key).search(clause)
                and evidence_pattern(key).search(text)
            ):
                if key not in groups[tactic]:
                    groups[tactic].append(key)
                return True
        return False

    segments = ["", *_positive_segments(text), ""]
    for index, clause in enumerate(segments[1:-1], 1):
        if not clause:
            continue
        previous = segments[index - 1][-100:]
        following = segments[index + 1][:100]
        context = f"{previous} {clause}"
        threat = _THREAT.search(clause)
        if (
            re.search(r"\b(?:unless you|if you fail to|or else) pay\b", clause)
            and threat
        ):
            high_payment |= cite(Tactic.PAYMENT, clause, CueId.DEMAND)
        contextual_high |= _contextual_risk(clause, previous, cite)
        _access_risk(clause, context, cite)
        condition = financial_condition(clause, previous, following)
        if condition and all(
            evidence_pattern(key).search(text) and evidence_pattern(key).search(source)
            for key in condition
        ):
            for key in condition:
                cite(Tactic.PAYMENT, text, key)
            high_payment = True
        high_payment |= _payment_risk(clause, context, following, cite)
        if re.search(r"\b(?:your )?bank (?:account|card|access)\b", clause) and (
            threat or _PRESSURE.search(clause)
        ):
            cite(Tactic.PRESSURE, clause, CueId.ACCOUNT)
        if role := _ROLE.search(clause):
            cite(Tactic.IMPERSONATION, role[0], *_ROLES)
        if secrecy := _SECRECY.search(clause):
            cite(
                Tactic.PRESSURE,
                secrecy[0],
                CueId.SECRETLY,
                CueId.CONFIDENTIAL,
                CueId.TELL,
                CueId.QUIET,
                CueId.SEPARATE,
                CueId.SECRECY,
                CueId.DISCREET,
            )
        if threat:
            cite(Tactic.PRESSURE, threat[0], *_THREAT_CUES)
        if pressure := _PRESSURE.search(clause):
            cite(
                Tactic.PRESSURE,
                pressure[0],
                CueId.URGENT,
                CueId.IMMEDIATE,
                CueId.NOW,
                CueId.ASAP,
                CueId.HURRY,
                CueId.URGENTLY,
                CueId.MINS,
                CueId.MINUTES,
            )
        if _LINK.search(clause) or re.search(
            r"\b(?:sign in|click here|tap here|login link|sign-in link)\b", clause
        ):
            cite(Tactic.OTHER, clause, *_DESTINATION_CUES)

    high = (
        contextual_high
        or bool(groups[Tactic.DISCLOSURE])
        or (high_payment and bool(groups[Tactic.PAYMENT]))
    )
    # Reserve the longest spans first, just as AnalysisResult does. Then emit
    # the surviving evidence in tactic order, regardless of discovery order.
    candidates = dict.fromkeys(key for group in groups.values() for key in group)
    selected = set()
    remaining = text
    for key in sorted(candidates, key=lambda k: -len(TEMPLATES[k].phrase)):
        remaining, hits = evidence_pattern(key).subn(" ", remaining)
        if hits:
            selected.add(key)
    ids = [key for key in candidates if key in selected]
    tactic = next((key for key, value in groups.items() if value), Tactic.OTHER)
    band = (
        RiskBand.HIGH if high and ids else RiskBand.VERIFY if ids else RiskBand.UNKNOWN
    )
    # Keep a reviewed subphrase when an entire short request would echo.
    if ids and not re.search(r"\w", remaining):
        shorter = {
            CueId.CODE: CueId.TOKEN,
            CueId.PASSWORD: CueId.SECRET,
            CueId.GIFT: CueId.CARDS,
            CueId.PAY_NOW: CueId.PAY,
            CueId.DEPOSIT: CueId.DEPOSIT_NOUN,
            CueId.PAY_FEE: CueId.FEE,
        }
        if ids[0] in shorter:
            ids = [shorter[ids[0]]]
        elif len(ids) > 1:
            ids = ids[:1]
        else:
            return Decision(RiskBand.UNKNOWN, Tactic.OTHER, ())
    return Decision(band, tactic, tuple(ids))


def classify(masked_text: str) -> Decision:
    active, frames = scope(masked_text)
    direct = _direct(active, masked_text)
    if direct.band == RiskBand.HIGH:
        return direct
    linked = relate(frames, masked_text)
    if linked and (
        linked.band == RiskBand.HIGH
        or direct.band == RiskBand.UNKNOWN
        or (
            direct.tactic == Tactic.PRESSURE
            and CueId.LINK not in direct.cue_ids
            and CueId.CLICK not in direct.cue_ids
        )
        or linked.tactic == Tactic.DISCLOSURE
    ):
        return Decision(
            linked.band,
            linked.tactic,
            tuple(hit.key for hit in linked.evidence),
            tuple(hit.phrase for hit in linked.evidence),
        )
    return direct


def analyze(request: AnalysisRequest) -> AnalysisResult:
    def match(masked: str) -> tuple[RiskBand, tuple[CueId, ...], tuple[str, ...]]:
        decision = classify(masked)
        return (
            decision.band,
            decision.cue_ids,
            decision.excerpts
            or tuple(TEMPLATES[key].phrase for key in decision.cue_ids),
        )

    return analyze_request(request, match, rules_version=RULES_VERSION)
