import pytest

from scamshield.core.contracts import AnalysisRequest, RiskBand, analyze_request
from scamshield.core.cues import CueId
from scamshield.core.masking import mask_text
from scamshield.pipeline.contracts import SyntheticRecord


@pytest.mark.parametrize(
    ("prefix", "seed", "token"),
    [
        ("Email ", "test+seed@example.invalid", "[EMAIL]"),
        ("Call ", "+91 98765 43210", "[PHONE]"),
        ("Call ", "(202) 555-0198", "[PHONE]"),
        ("Account number: ", "123456789012", "[ACCOUNT]"),
        ("Account no. is ", "123 456 789", "[ACCOUNT]"),
        ("A/C ", "AB-109988", "[ACCOUNT]"),
        ("Card ", "1234 5678 9012 3456", "[ACCOUNT]"),
        ("Send the code ", "451239", "[CODE]"),
        ("One-time password: ", "451 239", "[CODE]"),
        ("Verification code is ", "A54B1Z", "[CODE]"),
        ("OTP: ", "１２３４５６", "[CODE]"),
        (
            "Open https://example.invalid/pay?",
            "token=secret&ref=private",
            "[URL_PARAMS]",
        ),
        ("Open www.example.invalid?", "pin=1234#extra", "[URL_PARAMS]"),
    ],
)
def test_redaction(prefix, seed, token, caplog):
    message = prefix + seed + " now"
    expected = prefix + token + " now"
    assert mask_text(message) == expected
    assert mask_text(expected) == expected
    record = SyntheticRecord.model_validate(
        {
            "source_id": "syn-001",
            "batch_id": "demo-01",
            "event_at": "2026-01-01T00:00:00Z",
            "text": message,
        },
        context={"batch_id": "demo-01"},
    )

    def inspect(masked):
        assert masked == "Urgent " + expected
        return RiskBand.VERIFY, (CueId.URGENT,)

    cue = analyze_request(AnalysisRequest(text="Urgent " + message), inspect)
    assert record.text == expected
    assert cue.cues[0].excerpt == "urgent"
    assert seed not in record.model_dump_json() + cue.model_dump_json() + caplog.text


def test_preserve_context():
    text = "Never share your code. Pay a deposit to unlock your interview."
    assert mask_text(text) == text


@pytest.mark.parametrize(
    "separator", [" ", "\u200b", "\u2013"], ids=["space", "zwsp", "dash"]
)
def test_grouped_otp_has_no_residual_digits(separator):
    message = "OTP " + separator.join(("98", "76", "12"))
    residual = sum(char.isdigit() for char in mask_text(message))
    assert residual == 0
