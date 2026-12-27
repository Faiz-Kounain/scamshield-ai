"""Deterministic English rules over masked clauses, shared by HTTP and Silver."""

import re
from typing import NamedTuple

from .contracts import (
    AnalysisRequest,
    AnalysisResult,
    RiskBand,
    Tactic,
    analyze_request,
)
from .cues import RULES_VERSION, TEMPLATES, CueId, evidence_pattern


# Ordered groups also define the single primary tactic for analytics.
class Decision(NamedTuple):
    band: RiskBand
    tactic: Tactic
    cue_ids: tuple[CueId, ...]


_QUOTES = re.compile(r"""“[^”]*”|"[^"]*"|(?<!\w)'[^']*'(?!\w)|‘[^’]*’""")
_BOUNDARY = re.compile(r"[.!?;\n]+|,\s*|\b(?:but|however|instead|then|and)\b")
_WARNING = re.compile(
    r"\b(?:never|not|no need to|avoid|don['’]?t|won['’]?t|cannot|can['’]?t|"
    r"beware|warning|scam example|fraud alert|scammers?|fraudsters?|"
    r"no legitimate|no bank|no company|no employer|no recruiter|should refuse|is a scam|is fraudulent|refuse to|no one|no payment|no fee|would never)\b"
)
_REQUEST = re.compile(
    r"\b(?:send|share|give|provide|tell|forward|reveal|disclose|confirm|supply|send over|type|tell me|hand over|"
    r"reply(?: with)?|text|message|read out|enter|submit|what(?:'s| is)|i need)"
    r" (?:me |us |to me |to us )?(?:the |your |my |this |a |an )?"
    r"(?:(?:bank|account|login|upi|atm|email|verification|one[- ]time|security|access|debit card|credit card) ){0,2}"
    r"(otp|code|password|pin|credentials|passcode)\b"
)
_SECRETS = {
    "otp": CueId.OTP,
    "password": CueId.SECRET,
    "code": CueId.TOKEN,
    "pin": CueId.PIN,
    "credentials": CueId.LOGIN_INFO,
    "passcode": CueId.PASS,
}
_PAY = re.compile(
    r"\b(?:pay(?! (?:attention|respects|day)\b)|transfer|send|wire|remit|buy|purchase|"
    r"requires?|make|submit|deposit)\b"
    r"(?: [\w₹$-]+){0,4} (?:fee|deposit|payment|money|funds|cash|gift cards?|"
    r"rupees|inr|rs|[\u20b9$] ?\d+|\d+|\[redacted\])(?=\W|$)|\bpay (?:now|immediately|up|today|online|here|or|to claim|to unlock|to secure|for the job|for an interview|in secret)\b"
)
_SECRECY = re.compile(
    r"\b(?:secret|secretly|confidential|quiet|discreet|between us|don't tell|do not tell)\b"
)
_THREAT = re.compile(
    r"\b(?:blocked|suspended|disconnected|closed|freeze|frozen|arrested|lose|terminated|penalty|legal action|arrest|block|suspend)\b"
)
_ROLE = re.compile(
    r"\b(?:i am|i'm|this is|from|on behalf of|as|your) (?:the |your )?(manager|boss|ceo|bank)\b"
)
_LINK = re.compile(
    r"\b(?:click|tap|visit|open|follow|log in|sign in|verify|use|update)\b.{0,48}(?:\blink\b|https?://|www\.|\[url\])"
)
_PRESSURE = re.compile(
    r"\b(?:urgent|urgently|immediately|asap|right now|act now|hurry|within \d+ minutes?)\b"
)


# Prefer longer reviewed evidence over one-word excerpts.
_PAYMENT_CUES = (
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
        for part in _BOUNDARY.split(sentence):
            part = part.strip()
            if not part:
                continue
            secrecy = re.match(
                r"(?:keep (?:it|this|the payment)|(?:do not|don't) tell (?:anyone|anybody|others)|be discreet)\b",
                part,
            )
            if (_WARNING.search(part) and not secrecy) or re.search(
                r"\b(?:example|sample|scam message|fake message|ignore this|fraudulent message)\s*:",
                part,
            ):
                break
            if secrecy and len(segments) > start:
                segments[-1] += " and " + part
            else:
                segments.append(part)
    return segments


def classify(masked_text: str) -> Decision:
    text = " ".join(masked_text.lower().replace("’", "'").split())
    # Treat destinations and markup as opaque. They cannot supply evidence.
    text = re.sub(r"https?://\S+|www\.\S+", "[url]", text)
    text = re.sub(r"<[^>]*>", "[markup]", text)
    text = text.replace("[code]", "[redacted]")
    groups: dict[Tactic, list[CueId]] = {t: [] for t in Tactic}
    high_payment = False

    def cite(tactic: Tactic, clause: str, *choices: CueId) -> None:
        for key in choices:
            if evidence_pattern(key).search(text) and re.search(
                rf"(?<!\w){re.escape(TEMPLATES[key].phrase)}(?!\w)", clause
            ):
                if key not in groups[tactic]:
                    groups[tactic].append(key)
                return

    for clause in _positive_segments(text):
        # Pair pressure only with a demand from this same segment.
        threat = _THREAT.search(clause)
        if (
            re.search(r"\b(?:unless you|if you fail to|or else) pay\b", clause)
            and threat
        ):
            cite(Tactic.PAYMENT, clause, CueId.DEMAND)
            high_payment = True
        confidential = re.search(
            r"\b(?:keep (?:it|this|the payment) (?:a )?(?:secret|quiet|confidential)|in secret|secretly|(?:do not|don't) tell|between us|be discreet)\b",
            clause,
        )
        for request in _REQUEST.finditer(clause):
            if request[1] == "code" and re.search(
                r"\b(?:dress|postal|source|discount|promo|zip) code\b", clause
            ):
                continue
            cite(
                Tactic.DISCLOSURE,
                request[0],
                CueId.CODE,
                CueId.PASSWORD,
                _SECRETS[request[1]],
            )
        payment = _PAY.search(clause)
        if payment and re.search(
            r"\b(?:payment received|already paid|fee paid|payment confirmation|payment receipt)\b",
            payment[0],
        ):
            payment = None
        if payment:
            cite(Tactic.PAYMENT, payment[0], *_PAYMENT_CUES)
            if re.search(
                r"\b(?:interview|job|prize|winnings|lottery|recruitment|reward|hired)\b",
                clause,
            ) and re.search(
                r"\b(?:to|for|before|unlock|claim|secure|advance|registration|processing|requires?|must|deposit)\b",
                clause,
            ):
                high_payment = True
                cite(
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
                )
            elif re.search(r"\b(?:parcel|delivery)\b", clause):
                cite(Tactic.PAYMENT, clause, CueId.PARCEL, CueId.DELIVERY)
            if confidential or threat:
                high_payment = True
        elif re.search(r"\b(?:payment|fee)\b", clause):
            cite(Tactic.PAYMENT, clause, CueId.PAYMENT, CueId.FEE)
        if re.search(r"\b(?:your )?bank (?:account|card|access)\b", clause) and (
            threat or _PRESSURE.search(clause)
        ):
            cite(Tactic.PRESSURE, clause, CueId.ACCOUNT)
        if role := _ROLE.search(clause):
            cite(
                Tactic.IMPERSONATION,
                role[0],
                CueId.MANAGER,
                CueId.BOSS,
                CueId.CEO,
                CueId.BANK,
            )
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
                CueId.MINUTES,
            )
        if _LINK.search(clause) or re.search(
            r"\b(?:sign in|click here|tap here|login link|sign-in link)\b", clause
        ):
            cite(Tactic.OTHER, clause, *_DESTINATION_CUES)

    high = bool(groups[Tactic.DISCLOSURE]) or (
        high_payment and bool(groups[Tactic.PAYMENT])
    )
    # Cite in tactic order and avoid overlapping evidence.
    ids: list[CueId] = []
    for group in groups.values():
        for key in group:
            if not any(
                re.search(
                    rf"\b{re.escape(TEMPLATES[key].phrase)}\b", TEMPLATES[prior].phrase
                )
                for prior in ids
            ):
                ids.append(key)
    tactic = next((key for key, value in groups.items() if value), Tactic.OTHER)
    band = (
        RiskBand.HIGH if high and ids else RiskBand.VERIFY if ids else RiskBand.UNKNOWN
    )
    # Keep a reviewed subphrase when an entire short request would echo.
    remaining = text
    for key in sorted(ids, key=lambda k: -len(TEMPLATES[k].phrase)):
        remaining = evidence_pattern(key).sub(" ", remaining)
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


def analyze(request: AnalysisRequest) -> AnalysisResult:
    def match(masked: str) -> tuple[RiskBand, tuple[CueId, ...]]:
        decision = classify(masked)
        return decision.band, decision.cue_ids

    return analyze_request(request, match, rules_version=RULES_VERSION)
