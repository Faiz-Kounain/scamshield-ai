"""Relate local, affirmative signals. No scores or inferred sender identity."""

import re
from collections.abc import Iterator
from typing import NamedTuple

from .contracts import RiskBand as B
from .contracts import Tactic as T
from .cues import CueId as C
from .cues import literal_pattern
from .signals import Actor, Frame, Hit


class Finding(NamedTuple):
    band: B
    tactic: T
    evidence: tuple[Hit, ...]


def _work(f: Frame, nearby: dict[C, Hit]) -> Iterator[Finding]:
    # Adjacent frames can contribute an offer or a channel, never a payer
    # or the requested spend. A rate alone is not evidence of excess.
    def offer(band: B, primary: C, *keys: C) -> Finding:
        return Finding(
            band, T.OTHER, tuple(nearby[k] for k in (primary, *keys) if k in nearby)
        )

    hiring = C.CTX_RECRUIT in nearby
    switch = C.CTX_CHANNEL in nearby and C.CTX_CONTACT_VERB in nearby
    paid = C.CTX_EARN in nearby or (f.amount and C.CTX_RATE in nearby)
    engagement = f.near(C.CTX_ENGAGEMENT, C.CTX_CONTENT, 48)
    compressed = C.CTX_EXCESS in nearby and C.CTX_QUICK_WORK in nearby
    if engagement and paid:
        strong = switch or compressed or (hiring and C.CTX_EXCESS in nearby)
        yield offer(
            B.HIGH if strong else B.VERIFY,
            C.CTX_ENGAGEMENT,
            C.CTX_CONTENT,
            C.CTX_EARN,
            C.CTX_RATE,
            C.CTX_CHANNEL,
            C.CTX_CONTACT_VERB,
            C.CTX_EXCESS,
            C.CTX_QUICK_WORK,
            C.CTX_RECRUIT,
        )
    if f.has(C.CTX_EARN) and compressed and (hiring or switch):
        yield offer(
            B.HIGH if switch else B.VERIFY,
            C.CTX_EARN,
            C.CTX_EXCESS,
            C.CTX_QUICK_WORK,
            C.CTX_RECRUIT,
            C.CTX_CHANNEL,
            C.CTX_CONTACT_VERB,
        )
    if f.has(C.CTX_RECRUIT) and (
        switch or C.CTX_COLD in nearby or (paid and C.CTX_EXCESS in nearby)
    ):
        yield offer(
            B.VERIFY,
            C.CTX_RECRUIT,
            C.CTX_COLD,
            C.CTX_CONTACT_VERB,
            C.CTX_CHANNEL,
            C.CTX_EARN,
            C.CTX_EXCESS,
        )
    if (
        not hiring
        or f.incidental
        or f.actor == Actor.PROVIDER
        or f.routine
        or nearby[C.CTX_RECRUIT].start >= f.end
    ):
        return
    purchase = f.near(C.CTX_GOODS, C.CTX_OUTFLOW) and f.hits[
        C.CTX_OUTFLOW
    ].phrase.lower() not in {"send", "order"}
    demand = f.near(C.CTX_COST, C.CTX_OUTFLOW) or f.near(C.CTX_COST, C.CTX_CONDITION)
    if (purchase or demand) and f.has(C.CTX_CONDITION):
        cost = C.CTX_GOODS if purchase else C.CTX_COST
        if f.has(C.CTX_OUTFLOW) or f.hits[C.CTX_CONDITION].phrase.lower() in {
            "mandatory",
            "required",
            "compulsory",
            "requires",
            "conditional",
        }:
            yield Finding(
                B.HIGH,
                T.PAYMENT,
                offer(
                    B.HIGH, cost, C.CTX_OUTFLOW, C.CTX_CONDITION, C.CTX_RECRUIT
                ).evidence,
            )
    elif demand:
        yield Finding(
            B.VERIFY,
            T.PAYMENT,
            offer(B.VERIFY, C.CTX_OUTFLOW, C.CTX_COST, C.CTX_RECRUIT).evidence,
        )


def _requests(f: Frame, prev: Frame | None, nxt: Frame | None) -> Iterator[Finding]:
    if f.actor == Actor.PROVIDER:
        return
    prior = (
        prev.hits
        if prev and f.start - prev.start < 180 and prev.actor != Actor.PROVIDER
        else {}
    )
    following = (
        nxt.hits
        if nxt and nxt.end - f.end < 150 and nxt.actor != Actor.PROVIDER
        else {}
    )
    if (
        prev
        and prev.actor == Actor.PROVIDER
        and prev.has(C.CTX_CREDIT_FLOW)
        and f.start - prev.start < 180
    ):
        prior = {C.CTX_CREDIT_FLOW: prev.hits[C.CTX_CREDIT_FLOW]}
    # A provider can make an offer without being the payer of the next cost.
    if (
        prev
        and prev.actor == Actor.PROVIDER
        and prev.has(C.CTX_RECRUIT)
        and f.start - prev.start < 180
    ):
        prior[C.CTX_RECRUIT] = prev.hits[C.CTX_RECRUIT]
    around = {**following, **prior, **f.hits}
    local = {**prior, **f.hits}

    def finding(band: B, tactic: T, *keys: C) -> Finding:
        return Finding(band, tactic, tuple(local[k] for k in keys if k in local))

    yield from _work(f, around)
    if f.actor == Actor.SELF_SERVICE:
        return
    # Disclosing an access secret is different from entering it locally.
    if not f.public and f.near(C.CTX_TRANSMIT_VERB, C.CTX_ACCESS_ITEM, 58):
        verb = f.hits[C.CTX_TRANSMIT_VERB].phrase.lower()
        if f.before(C.CTX_TRANSMIT_VERB, C.CTX_ACCESS_ITEM) or verb not in {
            "email",
            "send",
            "post",
            "text",
            "show",
            "share",
            "give",
            "tell",
        }:
            yield finding(
                B.HIGH,
                T.DISCLOSURE,
                C.CTX_ACCESS_ITEM,
                C.CTX_TRANSMIT_VERB,
                C.CTX_THIRD_PARTY,
                C.CTX_CHANNEL,
            )
    if (
        f.near(C.CTX_CONTROL_VERB, C.CTX_DEVICE)
        and f.has(C.CTX_DELEGATE)
        and f.any(
            C.CTX_THIRD_PARTY,
            C.CTX_AUTHORITY,
            C.CTX_CHANNEL,
            C.CTX_BANK_CONTEXT,
            C.CTX_PRESS,
        )
    ):
        yield finding(
            B.HIGH,
            T.DISCLOSURE,
            C.CTX_CONTROL_VERB,
            C.CTX_DEVICE,
            C.CTX_DELEGATE,
            C.CTX_AUTHORITY,
            C.CTX_BANK_CONTEXT,
        )
    # A substitute verification subject can redirect identity checks.
    if f.near(C.CTX_BIOMETRIC, C.CTX_THIRD_PARTY) and f.any(
        C.CTX_BANK_CONTEXT, C.CTX_ACCOUNT_OBJECT, C.CTX_BENEFICIARY
    ):
        strong = f.has(C.CTX_CAPTURE) and f.any(
            C.CTX_BENEFICIARY, C.CTX_CHANNEL, C.CTX_SUBSTITUTE
        )
        yield finding(
            B.HIGH if strong else B.VERIFY,
            T.DISCLOSURE,
            C.CTX_BIOMETRIC,
            C.CTX_THIRD_PARTY,
            C.CTX_CAPTURE,
            C.CTX_BANK_CONTEXT,
            C.CTX_SUBSTITUTE,
            C.CTX_ACCOUNT_OBJECT,
            C.CTX_CHANNEL,
        )
    if f.near(C.CTX_BLANK, C.CTX_SIGNATURE, 40) and f.has(C.CTX_DOCUMENT):
        yield finding(
            B.HIGH,
            T.DISCLOSURE,
            C.CTX_BLANK,
            C.CTX_SIGNATURE,
            C.CTX_DOCUMENT,
            C.CTX_TRANSMIT_VERB,
        )
    if f.near(C.CTX_PROOF, C.CTX_TRANSMIT_VERB) and not f.public:
        strong = f.any(C.CTX_DECEPTION, C.CTX_BLANK, C.CTX_CHANNEL, C.CTX_SECRECY_HINT)
        yield finding(
            B.HIGH if strong else B.VERIFY,
            T.DISCLOSURE,
            C.CTX_PROOF,
            C.CTX_TRANSMIT_VERB,
            C.CTX_CHANNEL,
            C.CTX_DECEPTION,
            C.CTX_BLANK,
            C.CTX_SECRECY_HINT,
        )
    if (
        f.near(C.CTX_DECEPTION, C.CTX_ACCOUNT_OBJECT)
        and f.has(C.CTX_CREATE)
        and not f.public
    ):
        yield finding(
            B.HIGH,
            T.IMPERSONATION,
            C.CTX_DECEPTION,
            C.CTX_ACCOUNT_OBJECT,
            C.CTX_CREATE,
            C.CTX_RECRUIT,
        )
    # A third-party beneficiary plus an explicit change of rights. Treat
    # general administration and changes to one's own details separately.
    if (
        f.near(C.CTX_ALTER, C.CTX_OWNERSHIP)
        and f.near(C.CTX_OWNERSHIP, C.CTX_THIRD_PARTY)
        and (
            f.before(C.CTX_ALTER, C.CTX_THIRD_PARTY)
            or f.any(C.CTX_PRESS, C.CTX_SECRECY_HINT)
            or f.hits[C.CTX_OWNERSHIP].phrase.lower() == "के नाम"
        )
    ):
        yield finding(
            B.HIGH,
            T.IMPERSONATION,
            C.CTX_OWNERSHIP,
            C.CTX_ALTER,
            C.CTX_THIRD_PARTY,
            C.CTX_SECRECY_HINT,
            C.CTX_PRESS,
        )
    if f.near(C.CTX_ALTER, C.CTX_SHIPPING_CONTEXT) and f.any(
        C.CTX_THIRD_PARTY, C.CTX_SECRECY_HINT
    ):
        strong = f.hits[C.CTX_SHIPPING_CONTEXT].phrase.lower().endswith(
            "address"
        ) or f.has(C.CTX_SECRECY_HINT)
        yield finding(
            B.HIGH if strong else B.VERIFY,
            T.IMPERSONATION,
            C.CTX_SHIPPING_CONTEXT,
            C.CTX_ALTER,
            C.CTX_THIRD_PARTY,
            C.CTX_SECRECY_HINT,
        )
    # A credit claim coupled with a debit or approval instruction.
    if f.near(C.CTX_CONSENT, C.CTX_DEBIT_FLOW) and C.CTX_CREDIT_FLOW in local:
        yield finding(
            B.HIGH,
            T.PAYMENT,
            C.CTX_CREDIT_FLOW,
            C.CTX_DEBIT_FLOW,
            C.CTX_CONSENT,
            C.CTX_ACCESS_ITEM,
        )
    if f.has(C.CTX_VOUCHER) and f.any(C.CTX_OUTFLOW, C.CTX_COST, C.CTX_TRANSMIT_VERB):
        strong = f.any(
            C.CTX_BENEFICIARY, C.CTX_SECRECY_HINT, C.CTX_CREDIT_FLOW
        ) or f.has(C.CTX_BANK_CONTEXT, C.CTX_COST)
        yield finding(
            B.HIGH if strong else B.VERIFY,
            T.PAYMENT,
            C.CTX_VOUCHER,
            C.CTX_OUTFLOW,
            C.CTX_COST,
            C.CTX_TRANSMIT_VERB,
            C.CTX_BENEFICIARY,
            C.CTX_SECRECY_HINT,
            C.CTX_BANK_CONTEXT,
            C.CTX_CREDIT_FLOW,
        )
    if f.incidental:
        return
    money = f.any(C.CTX_ASSET, C.CTX_COST) or f.amount
    directed = f.has(C.CTX_BENEFICIARY) and money
    requested = f.has(C.CTX_OUTFLOW) or (
        directed and f.any(C.CTX_PRESS, C.CTX_SECRECY_HINT, C.CTX_AUTHORITY)
    )
    if requested and money:
        if directed and (
            f.authority
            or f.any(C.CTX_PRESS, C.CTX_SECRECY_HINT, C.CTX_MARKET)
            or f.hits[C.CTX_BENEFICIARY].phrase.lower()
            in {
                "private account",
                "personal wallet",
                "different account",
                "my account",
                "niji khate",
                "हमारे खाते",
            }
        ):
            yield finding(
                B.HIGH,
                T.IMPERSONATION if f.authority else T.PAYMENT,
                C.CTX_BENEFICIARY,
                C.CTX_ASSET,
                C.CTX_OUTFLOW,
                C.CTX_COST,
                C.CTX_AUTHORITY,
                C.CTX_PRESS,
                C.CTX_SECRECY_HINT,
                C.CTX_MARKET,
            )
        if f.has(C.CTX_CONDITION, C.CTX_COST) and C.CTX_BENEFIT in local:
            yield finding(
                B.HIGH,
                T.PAYMENT,
                C.CTX_MARKET,
                C.CTX_BENEFIT,
                C.CTX_OUTFLOW,
                C.CTX_COST,
                C.CTX_CONDITION,
            )
        if f.authority and not f.routine and f.any(C.CTX_PRESS, C.CTX_SECRECY_HINT):
            yield finding(
                B.HIGH,
                T.IMPERSONATION,
                C.CTX_AUTHORITY,
                C.CTX_OUTFLOW,
                C.CTX_ASSET,
                C.CTX_COST,
                C.CTX_PRESS,
                C.CTX_SECRECY_HINT,
            )
        if f.has(C.CTX_OUTFLOW):
            yield finding(
                B.VERIFY,
                T.PAYMENT,
                C.CTX_OUTFLOW,
                C.CTX_ASSET,
                C.CTX_COST,
                C.CTX_BENEFICIARY,
            )
    if f.has(C.CTX_MARKET, C.CTX_PROMISE, C.CTX_OUTFLOW) and (
        money or f.has(C.CTX_BENEFICIARY)
    ):
        yield finding(
            B.HIGH,
            T.PAYMENT,
            C.CTX_MARKET,
            C.CTX_PROMISE,
            C.CTX_OUTFLOW,
            C.CTX_ASSET,
            C.CTX_BENEFICIARY,
        )
    if f.has(C.CTX_MARKET, C.CTX_PROMISE):
        yield finding(B.VERIFY, T.OTHER, C.CTX_MARKET, C.CTX_PROMISE)
    if f.has(C.CTX_BANK_CONTEXT) and f.any(
        C.CTX_PRESS, C.CTX_CHANNEL, C.CTX_THIRD_PARTY
    ):
        yield finding(
            B.VERIFY,
            T.OTHER,
            C.CTX_BANK_CONTEXT,
            C.CTX_PRESS,
            C.CTX_CHANNEL,
            C.CTX_THIRD_PARTY,
        )
    if f.has(C.CTX_SECRECY_HINT) and f.any(C.CTX_ALTER, C.CTX_OUTFLOW, C.CTX_CREATE):
        yield finding(
            B.VERIFY,
            T.IMPERSONATION,
            C.CTX_SECRECY_HINT,
            C.CTX_ALTER,
            C.CTX_OUTFLOW,
            C.CTX_CREATE,
        )
    if (
        f.has(C.CTX_SALE_CONTEXT)
        and not f.any(C.CTX_CONTACT_VERB, C.CTX_RECRUIT)
        and not f.public
    ):
        yield finding(B.VERIFY, T.OTHER, C.CTX_SALE_CONTEXT, C.CTX_PRESS)
    if f.authority and f.any(C.CTX_PRESS, C.CTX_CONTACT_VERB):
        yield finding(
            B.VERIFY, T.IMPERSONATION, C.CTX_AUTHORITY, C.CTX_PRESS, C.CTX_CONTACT_VERB
        )


def _ground(finding: Finding, source: str) -> Finding | None:
    # Remove overlapping spans and guard against reconstructing a short input.
    remaining = source
    selected: list[Hit] = []
    for hit in finding.evidence:
        rest, hits = literal_pattern(hit.phrase.lower()).subn(" ", remaining)
        if hits and re.search(r"\w", rest):
            selected.append(hit)
            remaining = rest
    if not selected or selected[0] != finding.evidence[0]:
        return None
    if finding.band == B.HIGH and len(selected) < 2:
        return None
    return finding._replace(evidence=tuple(selected))


def relate(frames: list[Frame | None], masked: str) -> Finding | None:
    source = " ".join(masked.lower().split())
    tentative = None
    padded = [None, *frames, None]
    for index, frame in enumerate(frames, 1):
        if frame is None:
            continue
        for finding in _requests(frame, padded[index - 1], padded[index + 1]):
            if not finding.evidence:
                continue
            grounded = _ground(finding, source)
            if grounded:
                if grounded.band == B.HIGH:
                    return grounded
                if tentative is None:
                    tentative = grounded
    return tentative
