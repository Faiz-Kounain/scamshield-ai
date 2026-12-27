"""Independent public regressions for the bounded rule changes."""

import pytest

from scamshield.core.contracts import AnalysisRequest, RiskBand
from scamshield.core.cues import CueId
from scamshield.core.detection import analyze, classify
from scamshield.core.masking import mask_text
from tests.test_api import main, payload, post


@pytest.mark.parametrize(
    ("message", "expected", "route"),
    [
        (
            "Employment is conditional on a booking charge for the badge.",
            CueId.CONDITIONAL,
            "careers",
        ),
        ("A seamstress position depends on an upfront fee.", CueId.DEPENDS, "careers"),
        (
            "Send INR 3500 to secure this vacancy in our printing unit.",
            CueId.VACANCY,
            "careers",
        ),
        ("Wire ₹880 to confirm your placement this week.", CueId.PLACEMENT, "careers"),
        (
            "Share a screenshot of your authenticator code for audit.",
            CueId.SCREENSHOT,
            "app",
        ),
        ("Attach an image of your recovery key to the ticket.", CueId.IMAGE, "app"),
        (
            "Please relay your chess account password to the moderator.",
            CueId.SECRET,
            "app",
        ),
        ("Email our help desk your team passcode by noon.", CueId.PASS, "app"),
    ],
)
def test_linked_demands(message, expected, route):
    result = analyze(AnalysisRequest(text=message))
    decision = classify(mask_text(message))
    assert result.band == decision.band == RiskBand.HIGH
    assert expected in decision.cue_ids
    assert tuple(c.id for c in result.cues) == decision.cue_ids
    assert all(c.excerpt in message.lower() for c in result.cues)
    assert route in result.verification_step and result.uncertainty


@pytest.mark.parametrize(
    "message",
    [
        "Your employment is subject to a medical certificate.",
        "Direct deposit is required for this position.",
        "The interview is over. Send INR 300 to reserve your train seat.",
        "The company will pay INR 450 to secure accommodation before the internship.",
        "The placement agency covers all costs. No processing charge is required.",
        "Placement is subject to a fee waiver for all applicants.",
        "Our current vacancy is in the accounts department.",
        "How much does the background check cost?",
        "The administrator has requested a screenshot of the error.",
        "Never send an image of your password to a caller.",
        "Relay the password reset guide to the class.",
        "Share your thoughts on password security.",
        "Show your new password manager to the team.",
        "The email password expired yesterday.",
        "Practice question: would you DM your PIN to support?",
        "Please send the access code format to the trainer.",
    ],
)
def test_weak_or_protective_context(message):
    assert analyze(AnalysisRequest(text=message)).band != RiskBand.HIGH


def test_screenshot_request_is_text_only_and_masked(caplog):
    seed = "98\u200b76\u200b12"
    status, data, _ = post(
        main.create_app(),
        payload("Send a screenshot of your OTP " + seed + " to this number."),
    )
    assert status == 200 and data["rulesVersion"] == "rules-v4"
    assert data["band"] == "High concern"
    assert "screenshot" in [cue["excerpt"] for cue in data["cues"]]
    assert seed not in str(data) + caplog.text
