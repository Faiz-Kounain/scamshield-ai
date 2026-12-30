"""Reviewed pairs of money requests and conditional benefits in masked prose."""

import re

from .cues import CueId, evidence_pattern

# Each pair must be citable verbatim. Distinguish a work requirement from
# ordinary purchases and a promised credit from a normal checkout.
_WORK = (
    CueId.JOB,
    CueId.JOB_FEE,
    CueId.RECRUIT,
    CueId.RECRUITER,
    CueId.HIRED,
    CueId.APPOINTMENT,
    CueId.ONBOARDING,
    CueId.INTERNSHIP,
    CueId.TRAINEE,
    CueId.APPRENTICE,
    CueId.POSITION,
    CueId.HIRING,
    CueId.ROLE,
)
_HIRING = (
    *_WORK,
    CueId.VACANCY,
    CueId.PLACEMENT,
    CueId.EMPLOYMENT,
    CueId.SHORTLIST,
)
_INCOME = (
    CueId.INVESTMENT,
    CueId.BONUS,
    CueId.COMMISSION,
    CueId.WITHDRAW,
    CueId.EARNINGS,
    CueId.EARNING,
    CueId.PAYOUT,
    CueId.PROCEEDS,
    CueId.RETURNS,
    CueId.ESCROW,
    CueId.PRIZE,
    CueId.WIN,
    CueId.REWARD,
    CueId.LOTTERY,
    CueId.CASHBACK,
    CueId.REIMBURSE,
    CueId.REFUND,
)
_COST = (
    CueId.PROCESSING,
    CueId.FEE,
    CueId.FEES,
    CueId.DEPOSIT_NOUN,
    CueId.CHARGE,
    CueId.BOND,
    CueId.PAYMENT,
    CueId.MONEY,
    CueId.PAYING,
)
_GOODS = (CueId.KIT, CueId.PASS_ITEM, CueId.PURCHASE_ITEM, CueId.BUY_ITEM)
_FUNDING = (CueId.TOP_UP, CueId.RECHARGE, CueId.ADD_FUNDS)
_APPROVAL = (CueId.ACCEPT, CueId.AUTHORIZE, CueId.APPROVE, CueId.SCAN)
_CREDIT = (CueId.REFUND, CueId.CASHBACK, CueId.REIMBURSE, CueId.PAY_YOU, CueId.RECEIVE)
_OUTGOING = (CueId.COLLECT, CueId.DEBIT, CueId.QR, CueId.PAYMENT, CueId.UPI)

_SETTLED = re.compile(
    r"\b(?:waived|optional|paid in full|already paid|has been paid|received your payment|"
    r"reimbursed|refunded|receipt|cancelled|canceled|will reimburse|at our expense|free of charge|"
    r"has ended|is over|already finished|completed the job|will cover|on your behalf|"
    r"fee waiver|direct deposit|deposit refund)\b"
)
_DEMAND = re.compile(
    r"\b(?:pay|paying|wire|remit|transfer|send|submit|prepay|purchase|buy|"
    r"mandatory|compulsory|required|requires?|must be paid|have to pay|have paid|(?:only )?after .{0,40}is paid)\b"
)
_PURCHASE = re.compile(
    r"\b(?:buy|purchase|order|prepay)\b.{0,45}\b(?:pass|kit|equipment|tools|license|licence|uniform|badge|software)\b"
)
_FUND = re.compile(
    r"\b(?:top up|recharge|add)\b.{0,45}\b(?:wallet|balance|credit|credits|funds|money|account)\b"
)
_GATE = re.compile(
    r"\b(?:first|before|after|upfront|in advance|mandatory|compulsory|only if|only when|"
    r"required|must|depends on|(?:joining|registration|activation) fee|to (?:activate|secure|start|begin|join|reserve|unlock|claim|earn|"
    r"release|get|qualify|withdraw|receive|access|collect)|once you|in order to)\b"
)
_INCOMING = re.compile(
    r"\b(?:refund|cashback|reimbursement|pay you|receive (?:the |your |a )?(?:money|payment|funds|credit))\b"
)
_OUTFLOW = re.compile(
    r"\b(?:collect request|debit|qr|payment request|upi request|transfer request)\b"
)
_PREREQUISITE = re.compile(
    r"\b(?:conditional on|contingent on|subject to|depends on|requires?) "
    r"(?:(?:a|an|the|your|paying|sending|remitting|refundable|security|processing|"
    r"registration|joining|advance|upfront|training|verification|booking) ){0,5}"
    r"(?:fee|fees|charge|payment|bond|deposit)\b"
)
_AMOUNT_REQUEST = re.compile(
    r"\b(?:pay|send|transfer|wire|remit) (?:me |us |the sum of )?"
    r"(?:₹|\$|inr\b|rs\.?\s|rupees\b) *(?:\d+(?:,\d+)*\b|\[redacted\])"
)
_JOB_PURPOSE = re.compile(
    r"\b(?:to (?:secure|confirm|reserve|obtain|start|accept|join|unlock|get)|"
    r"before (?:joining|starting|you (?:start|join))|as a condition of)\b"
)
_PAYER = re.compile(
    r"\b(?:we|they|employer|company|business|agency|firm) (?:will |shall |must |can )?"
    r"(?:pay|transfer|send|wire|remit|cover)\b|\b(?:salary|stipend|wages|direct deposit|paid by us)\b"
)
# No link to an independent purchase, a routine expense or a fee paid by the employer.
_INCIDENTAL = re.compile(
    r"\b(?:meal|food|parking|rail|bus|travel|taxi|lunch|canteen|cafeteria|conference|"
    r"job fair|career fair|school|tuition|exam|insurance|subscription|membership|entry|gym)"
    r" (?:fees?|bill|fare|charge|money|dues|pass|ticket|premium)\b|"
    r"\b(?:work out|(?:we|employer|company) (?:will )?pay|will pay you)\b"
)


def incidental_cost(clause: str) -> bool:
    return bool(_SETTLED.search(clause) or _INCIDENTAL.search(clause))


def _first(text: str, choices: tuple[CueId, ...]) -> CueId | None:
    return next((cue for cue in choices if evidence_pattern(cue).search(text)), None)


def _hiring_cost(clause: str, context: str) -> tuple[CueId, ...]:
    """Bind the cost to a hiring condition, without ever quoting a price."""
    if _PAYER.search(clause):
        return ()
    if condition := _PREREQUISITE.search(clause):
        opportunity = _first(context, _HIRING)
        cost = _first(condition[0], _COST)
        link = _first(
            condition[0],
            (
                CueId.CONDITIONAL,
                CueId.CONTINGENT,
                CueId.SUBJECT_TO,
                CueId.DEPENDS,
                CueId.REQUIRES,
                CueId.REQUIRE,
            ),
        )
        if opportunity and cost and link:
            return cost, opportunity, link
    if request := _AMOUNT_REQUEST.search(clause):
        purpose = clause[request.end() : request.end() + 80]
        if purpose_link := _JOB_PURPOSE.search(purpose):
            target = _first(purpose[purpose_link.start() :], _HIRING)
            verb = _first(
                request[0],
                (CueId.PAY, CueId.TRANSFER, CueId.REMIT, CueId.WIRE, CueId.SEND_FUNDS),
            )
            if target and verb:
                return verb, target
    return ()


def financial_condition(
    clause: str, previous: str, following: str
) -> tuple[CueId, ...]:
    """Return an action and its linked purpose, or no escalation.

    Only carry a prior offer into a conditional demand. A following purpose
    must start with a connecting phrase. Empty segments delimit warnings.
    """
    if _SETTLED.search(clause):
        return ()
    prior = "" if _SETTLED.search(previous) else previous
    continuation = (
        following
        if re.match(r"^(?:to |so |before |only |otherwise |in order to )", following)
        else ""
    )
    context = f"{prior} {clause} {continuation}"
    approval = _first(clause, _APPROVAL)
    if approval and _OUTFLOW.search(clause) and _INCOMING.search(context):
        flow = _first(clause, _OUTGOING)
        credit = _first(context, _CREDIT)
        if flow and credit:
            return approval, flow, credit

    demand = f"{clause} {continuation}"
    if incidental_cost(clause):
        return ()
    if hiring := _hiring_cost(clause, context):
        return hiring
    if not _GATE.search(demand):
        return ()
    if _FUND.search(clause):
        cost = _first(clause, _FUNDING)
    elif _PURCHASE.search(clause):
        cost = _first(clause, _GOODS)
    elif _DEMAND.search(clause):
        cost = _first(clause, _COST)
    else:
        return ()
    if not cost:
        return ()
    # "Work" and "tasks" alone are too broad to link a fee to employment.
    benefit = _first(context, _WORK) or _first(context, _INCOME)
    if not benefit and cost in (*_GOODS, *_FUNDING):
        benefit = _first(context, (CueId.TASKS, CueId.WORK))
    if not benefit or (cost == CueId.BOND and benefit not in _WORK):
        return ()
    # A single reference to a deposit or a kit is not a solicitation.
    if cost in _GOODS and benefit not in (*_WORK, CueId.TASKS, CueId.WORK):
        return ()
    condition = _first(
        demand, (CueId.MUST_PAY, CueId.MANDATORY, CueId.REQUIRED, CueId.ADVANCE)
    )
    return (cost, benefit, condition) if condition else (cost, benefit)
