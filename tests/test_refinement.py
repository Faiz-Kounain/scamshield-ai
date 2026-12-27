"""Public development regressions. No labelled development bundle is needed."""

import pytest

from evaluation.refinement import CATEGORIES, check_split
from scamshield.core.contracts import AnalysisRequest, RiskBand
from scamshield.core.cues import RULES_VERSION, CueId
from scamshield.core.detection import analyze, classify
from scamshield.core.masking import mask_text


@pytest.mark.parametrize(
    "message,cues",
    [
        (
            "You must purchase the safety kit to start this internship.",
            {CueId.KIT, CueId.INTERNSHIP},
        ),
        (
            "Complete onboarding only after the security bond is paid.",
            {CueId.ONBOARDING, CueId.BOND},
        ),
        (
            "Your appointment letter is pending. A deposit is required before issue.",
            {CueId.APPOINTMENT, CueId.DEPOSIT_NOUN},
        ),
        (
            "To withdraw earnings, top up your account first.",
            {CueId.TOP_UP, CueId.WITHDRAW},
        ),
        (
            "Add money to the wallet to qualify for a commission.",
            {CueId.ADD_FUNDS, CueId.COMMISSION},
        ),
        (
            "Accept the collect request to receive your refund.",
            {CueId.ACCEPT, CueId.COLLECT},
        ),
        (
            "For account access please give the operator your pairing code.",
            {CueId.PAIRING},
        ),
        ("The installer needs your password. Send it to us by email.", {CueId.SECRET}),
        ("Send your cinema club password to me through chat.", {CueId.SECRET}),
        ("OTP मुझे बताएं।", {CueId.OTP, CueId.HINDI_TELL}),
        ("अपना PIN हमें भेजें अभी", {CueId.PIN, CueId.HINDI_SEND}),
        ("Pay a deposit to reserve the job.", {CueId.DEPOSIT, CueId.JOB_FEE}),
        ("Pay a fee to get the reward.", {CueId.PAY_FEE, CueId.REWARD}),
    ],
)
def test_contextual_evidence(message, cues):
    result = analyze(AnalysisRequest(text=message))
    assert result.band == RiskBand.HIGH
    assert result.rules_version == RULES_VERSION
    assert result.verification_step and result.uncertainty
    assert cues <= {c.id for c in result.cues}
    assert all(c.excerpt in message.lower() for c in result.cues)
    assert tuple(c.id for c in result.cues) == classify(mask_text(message)).cue_ids


@pytest.mark.parametrize(
    "message",
    [
        "The interview is over. Pay the gym fee before training.",
        "Your last job has ended. Pay the museum entry fee today.",
        "Please pay the membership fee before applying for a committee position.",
        "You must buy a pass to work out at this gym.",
        "Your placement office will reimburse the registration fee after the event.",
        "No deposit is required to start the internship.",
        "Do not approve a debit request to get a refund.",
        "Safety quiz: accept a collect request to receive your cashback?",
        "Show the courier your postal code at the depot.",
        "Never share your account password. Send it to us by email.",
        "अपना OTP हमें न भेजें।",
        "PIN मुझे कभी मत बताएं।",
        "Can you send me an estimate of the costs?",
        "The role is still open. Is there a fee?",
        "The kit can be purchased at the information desk.",
        "My refund is delayed and the wallet shows a fee.",
        "Send the password reset link by email.",
        "Please share the password policy with new staff.",
        "The deposit cleared before the interview began.",
        "Read the note at https://notice.invalid/earn?note=task.",
    ],
)
def test_context_controls(message):
    assert analyze(AnalysisRequest(text=message)).band != RiskBand.HIGH


def test_development_split_checks():
    def rows(prefix):
        for category in CATEGORIES:
            for i in range(12):
                family = prefix + category + chr(97 + i)
                yield {
                    "category": category,
                    "family": family,
                    "text": family,
                    "truth": "scam"
                    if i < 5
                    else "legitimate"
                    if i < 10
                    else "ambiguous",
                    "primary": prefix == "val"
                    and i < 10
                    and i % 5 < (4 if category in ("job", "payment") else 3),
                }

    dev = list(rows("dev"))
    val = list(rows("val"))
    check_split(dev, val)
    with pytest.raises(ValueError, match="families"):
        check_split(dev, [val[0] | {"family": dev[0]["family"]}, *val[1:]])
    with pytest.raises(ValueError, match="normalized"):
        check_split(dev, [val[0] | {"text": dev[0]["text"].upper()}, *val[1:]])
    with pytest.raises(ValueError, match="subset"):
        check_split(dev, [val[0] | {"primary": False}, *val[1:]])
