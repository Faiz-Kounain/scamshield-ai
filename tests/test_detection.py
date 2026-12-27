import re

import pytest

from scamshield.core.contracts import AnalysisRequest, RiskBand, Tactic
from scamshield.core.cues import RULES_VERSION, TEMPLATES
from scamshield.core.detection import analyze, classify
from scamshield.core.masking import mask_text


@pytest.mark.parametrize(
    ("text", "band", "tactic", "action"),
    [
        ("Please share your OTP with support", "HIGH", "DISCLOSURE", "card"),
        ("Send the code", "HIGH", "DISCLOSURE", "card"),
        ("Reply with your password", "HIGH", "DISCLOSURE", "app"),
        ("Send me your bank PIN right now", "HIGH", "DISCLOSURE", "card"),
        ("Please forward the verification code", "HIGH", "DISCLOSURE", "card"),
        ("Pay the registration fee before your interview", "HIGH", "PAYMENT", "campus"),
        ("Transfer money to claim your prize", "HIGH", "PAYMENT", "trust"),
        ("Please wire funds or your account will be frozen", "HIGH", "PAYMENT", "card"),
        ("I am your CEO. Buy gift cards in secret", "HIGH", "PAYMENT", "directory"),
        (
            "I am your manager. Pay now or lose access. Send your OTP",
            "HIGH",
            "DISCLOSURE",
            "card",
        ),
        ("Please pay a delivery fee for the parcel", "VERIFY", "PAYMENT", "retailer"),
        ("This is your boss. Urgent meeting", "VERIFY", "IMPERSONATION", "directory"),
        ("Urgent library deadline", "VERIFY", "PRESSURE", "trust"),
        ("Click the link to sign in", "VERIFY", "OTHER", "trust"),
        ("Pay now", "VERIFY", "PAYMENT", "trust"),
        (
            "Do not share your password. But send your OTP now",
            "HIGH",
            "DISCLOSURE",
            "card",
        ),
        ("No need to pay a deposit for the interview", "UNKNOWN", "OTHER", "trust"),
        ("Never share your OTP or send the code", "UNKNOWN", "OTHER", "trust"),
        ('Scam example: "Share your OTP"', "UNKNOWN", "OTHER", "trust"),
        ("The bus leaves at noon", "UNKNOWN", "OTHER", "trust"),
        ("Pay or you will be arrested", "HIGH", "PAYMENT", "trust"),
        ("Pay $500 to secure your job", "HIGH", "PAYMENT", "campus"),
        ("Send money and keep it secret", "HIGH", "PAYMENT", "trust"),
        ("Click here to verify your account", "VERIFY", "OTHER", "trust"),
        ("Hello", "UNKNOWN", "OTHER", "trust"),
    ],
)
def test_rules(text, band, tactic, action):
    result = analyze(AnalysisRequest(text=text))
    decision = classify(mask_text(text))
    assert result.band == decision.band == RiskBand[band]
    assert decision.tactic == Tactic[tactic]
    assert action in result.verification_step
    assert result.uncertainty and result.rules_version == RULES_VERSION
    assert tuple(c.id for c in result.cues) == decision.cue_ids
    normalized = " ".join(text.lower().split())
    for cue in result.cues:
        assert cue.reason == TEMPLATES[cue.id].reason
        assert cue.excerpt in normalized and cue.excerpt != normalized


@pytest.mark.parametrize(
    "text",
    [
        "Never send your OTP to a caller",
        "Do not pay the fee to get the job",
        "Don't reply with your password",
        "The bank will never ask you to send the code",
        "Send the postal code for delivery",
        "Urgent: your assignment is due today",
        "Pay your rent today. The office is closed",
        "Keep the meeting secret. Pay your bill online",
        "Warning: send your OTP is a scam",
        "Please pay attention to the interview",
        "Your prize is a book. Please pay the regular parking fee",
    ],
)
def test_no_high_by_keyword(text):
    assert analyze(AnalysisRequest(text=text)).band != RiskBand.HIGH


def test_private_request():
    message = "Share your OTP with me"
    result = analyze(AnalysisRequest(text=message))
    assert result.cues
    assert not re.search(
        r"safe|definitely|guarantee", result.model_dump_json(), re.IGNORECASE
    )
