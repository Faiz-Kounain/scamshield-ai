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


@pytest.mark.parametrize(
    ("message", "action"),
    [
        ("Your security desk says a PIN is required via SMS to proceed", "bank card"),
        ("For identity restoration disclose the recovery key to us", "official app"),
        (
            "Sign in at https://studio.invalid with your password for free cloud space",
            "app",
        ),
        ("Scholarship grant approved. Pay an upfront fee to claim it", "trust"),
        ("Move your balance to a safe account until the audit ends", "bank card"),
        ("Escrow notice: top up the wallet to release funds", "trust"),
        ("Read back your credit card CVV to unlock lounge access", "bank card"),
        ("Please give us remote access for keyboard repair", "official app"),
        (
            "This is your recruiter. Please pay a joining fee for the design studio",
            "campus",
        ),
        ("Shipping update: pay the customs charge into a private account", "retailer"),
        ("Your director here. Transfer funds urgently for the conference", "directory"),
        ("Conference refund: please scan the QR to receive money", "trust"),
        ("Wire this month's rent into a different account by noon", "trust"),
        ("Paste the cloud backup code into our help form", "official app"),
        ("Please send your email credentials over chat", "official app"),
        ("Transfer your pension to my personal account during the audit", "trust"),
        ("Pay the annual fee, or your archive will be deleted", "trust"),
        (
            "Is it safe to share an OTP? Instead, give me your app passcode",
            "official app",
        ),
    ],
)
def test_development_requests(message, action):
    result = analyze(AnalysisRequest(text=message))
    assert result.band == RiskBand.HIGH
    assert action in result.verification_step
    assert result.cues and result.uncertainty
    assert all(c.excerpt in message.lower() for c in result.cues)
    assert classify(mask_text(message)).cue_ids == tuple(c.id for c in result.cues)


@pytest.mark.parametrize(
    "message",
    [
        "Security lesson: why should you never tell anyone a PIN?",
        "Practice question: should we send the code over email?",
        "Enter your password in your own bookmarked portal.",
        "This is your director. The new studio opens at noon.",
        "Annual subscription payment received. Your old mailbox is closed.",
        "Please transfer money to your personal account for budgeting.",
        "Never enable remote access when a stranger calls.",
        "Pay the shipping charge at the collection counter.",
        "Do not scan a QR to receive money.",
        "The offer includes free lunch. Please pay your parking fee at reception.",
        "Your order was cancelled. A refund will be sent automatically.",
        "New number for the help desk. Pay attention to opening hours.",
        "Before the job interview please pay the parking fee at the gate.",
        "Please share your screen for the slide presentation.",
        "Read the code of conduct before class.",
        "A password is required on your own PC after restart.",
        "Never provide your card number by chat.",
        "Your loan processing fee was waived last Tuesday.",
        "The committee approved a grant for travel. Pay the rail fee at the station.",
        "Quiz: would you send your passcode in an email?",
        "Security lesson: never share your login details during a call.",
    ],
)
def test_development_context_controls(message):
    assert analyze(AnalysisRequest(text=message)).band != RiskBand.HIGH
