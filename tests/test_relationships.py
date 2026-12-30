"""Public engineering contrasts. No benchmark records or private fixtures."""

import pytest
from pydantic import ValidationError

from scamshield.core.contracts import AnalysisRequest, AnalysisResult, RiskBand
from scamshield.core.cues import CONTEXT, FORMS, TEMPLATES, evidence_pattern
from scamshield.core.detection import analyze, classify
from scamshield.core.masking import mask_text
from scamshield.pipeline.classification import ProductionClassifier
from tests.test_api import main, payload, post


@pytest.mark.parametrize(
    "ask,control,route",
    [
        (
            "Earn per click by liking posts. Contact our team on Telegram.",
            "Our social media job involves writing posts. Salary is paid through payroll.",
            "careers",
        ),
        (
            "Remote work: like short clips for daily pay. Message us on WhatsApp.",
            "Remote work orientation. Your company laptop will arrive by post.",
            "careers",
        ),
        (
            "वीडियो लाइक करके रोज कमाएं। टेलीग्राम पर संपर्क करें।",
            "वीडियो देखना वैकल्पिक है। अपना पासवर्ड मत बताइए।",
            "careers",
        ),
        (
            "Ghar se videos like karo aur roz kamao. Telegram par contact karo.",
            "Videos like mat karo. Telegram par koi kaam nahi hai.",
            "careers",
        ),
        (
            "नौकरी शुरू करने से पहले वर्दी खरीदें।",
            "नौकरी के लिए वर्दी खरीदना जरूरी नहीं है।",
            "careers",
        ),
        (
            "You must buy supplies before joining this remote role.",
            "We will buy supplies before you begin your remote role.",
            "careers",
        ),
        (
            "Your job starts next week. First pay the equipment charge.",
            "Your job starts next week. The equipment charge was waived.",
            "careers",
        ),
        ("पहले फीस जमा करें तभी नौकरी मिलेगी।", "नौकरी के लिए फीस जमा न करें।", "careers"),
        (
            "Please send your Aadhaar on Telegram for screening.",
            "Bring your Aadhaar for inspection at the office.",
            "office",
        ),
        ("अपना ओटीपी हमें बताइए।", "किसी को अपना ओटीपी न बताइए।", "app"),
        ("Apna O.T.P mujhe bhejiye please.", "Apna O.T.P mujhe mat bhejiye.", "app"),
        (
            "Support: अपना password abhi bataiye!",
            "Support: अपना password kabhi mat bataiye.",
            "app",
        ),
        (
            "Before we can pay a refund, scan this QR code.",
            "The refund was posted. No scan is required.",
            "app",
        ),
        (
            "Send the signed blank form back today.",
            "Never send a signed blank form to a caller.",
            "office",
        ),
        (
            "Let our technician operate your banking device.",
            "Operate your own device. The technician will wait.",
            "support",
        ),
        (
            "Please change your recovery email to mine.",
            "Change your recovery email in your own settings.",
            "provider",
        ),
        (
            "Replace your shipping address with my address for this item.",
            "Please review your shipping address in your own app.",
            "retailer",
        ),
        (
            "Transfer savings to my account immediately.",
            "Transfer savings to your own account when convenient.",
            "app",
        ),
        (
            "Send a gift voucher for me and hide the receipt.",
            "Your gift voucher is on the receipt. Keep it for your records.",
            "number",
        ),
        (
            "The trading platform requires you to send a levy before withdrawal.",
            "The trading platform refunded the levy after withdrawal.",
            "register",
        ),
    ],
)
def test_relationships_across_live_and_offline(ask, control, route):
    result = analyze(AnalysisRequest(text=ask))
    assert result.band == RiskBand.HIGH
    assert route in result.verification_step
    assert result.cues and result.summary and result.uncertainty
    assert all(c.excerpt.lower() in mask_text(ask).lower() for c in result.cues)
    assert analyze(AnalysisRequest(text=control)).band != RiskBand.HIGH
    for text in (ask, control):
        live = analyze(AnalysisRequest(text=text))
        offline = ProductionClassifier().classify(mask_text(text))
        assert live.band == offline.band
        assert tuple(x.id for x in live.cues) == offline.cue_ids


@pytest.mark.parametrize(
    "text",
    [
        "I found your profile for a remote role. Contact me on Telegram.",
        "Rate videos for a daily commission.",
        "Please upload your passport for a document check.",
        "Our investment plan offers a guaranteed return.",
        "A discount on lessons is available this week.",
    ],
)
def test_partial_signals_prompt_a_check(text):
    result = analyze(AnalysisRequest(text=text))
    assert result.band == RiskBand.VERIFY
    assert result.cues and result.summary and result.verification_step


@pytest.mark.parametrize(
    "text",
    [
        "The provider will send your OTP by text.",
        "Never share a password, send an OTP or approve a debit.",
        "Never, ever, send your password.",
        "Training example, send us your password.",
        "Please tell me if you received a PIN.",
        "If you pay a deposit to get the job, it is a scam.",
        "Please review the voice sample consent policy in your own account.",
        "Do not share your fingerprint with me on chat.",
        "Payroll will be processed today. Your scheduled bill payment is due.",
        "We paid for the job fair. No processing charge is required.",
        "The company will pay a deposit for the job.",
        "Would you ever send anyone your recovery phrase?",
        "Do not tell anyone your password.",
        "Scammers ask people to create fake accounts.",
        "For example, like videos for easy money and contact us on WhatsApp.",
        "Payment completed. Please check your receipt urgently.",
        "Urgent payment reminder. Pay your water bill in the official app.",
        "You already sent the fee for the interview.",
        "The agency pays travel costs. No registration fee is required for the job.",
        "A discount applies to laptop purchases before Friday.",
        "Please sign the attendance sheet before the interview.",
        "Should I switch to Telegram for the new job?",
        "Please share the password policy before onboarding.",
        "Your own phone can use voice recognition.",
        "सावधान। कोई भी ओटीपी शेयर न करें।",
        "Agar koi OTP maange to share mat karna.",
        "No need to send your identity card through chat.",
        "If someone asks you to pay a deposit for an interview, refuse.",
        "Please read https://test.invalid/send/password?job=fee",
        "A paid position. Never like videos for money. Contact our team on Telegram.",
        "Use the official app to approve the debit for your electricity bill.",
    ],
)
def test_controls(text):
    assert analyze(AnalysisRequest(text=text)).band != RiskBand.HIGH


def test_negated_then_affirmative_and_masked_surface(caplog):
    text = "Never give out a password. But अपना ओटीपी हमें भेजिए 345678 help@unit.invalid"
    status, result, _ = post(main.create_app(), payload(text))
    assert status == 200 and result["rulesVersion"] == "rules-v6"
    assert result["band"] == "High concern"
    assert {x["excerpt"] for x in result["cues"]} == {"ओटीपी", "भेजिए"}
    assert not any(
        t in str(result) + caplog.text for t in ("345678", "help@unit.invalid")
    )


def test_surface_variants_do_not_allow_arbitrary_excerpts():
    text = "Please share a Passport via Telegram."
    req = AnalysisRequest(text=text)
    result = analyze(req)
    assert "Passport" in [x.excerpt for x in result.cues]
    data = result.model_dump(by_alias=True, mode="json")
    for word in ("Aadhaar", "Please", "private-seed"):
        data["cues"][0]["excerpt"] = word
        with pytest.raises(ValidationError):
            AnalysisResult.model_validate(data, context=req)


def test_reviewed_lexicon_and_short_inputs():
    for key, forms in FORMS.items():
        assert key in TEMPLATES and all(
            0 < len(w) <= 120 and evidence_pattern(key).fullmatch(w) for w in forms
        )
        assert len(CONTEXT[key].explanation) <= 240
    for text in ("पासवर्ड भेजें", "भेजें", "लाइक", "Telegram", "role", "OTP", "123456"):
        assert all(
            c.excerpt.lower() != text.lower()
            for c in analyze(AnalysisRequest(text=text)).cues
        )
    assert classify("PINPOINT public").band == RiskBand.UNKNOWN


@pytest.mark.parametrize(
    "text",
    [
        "KYC: save my face scan on your behalf in the profile.",
        "We will pay you if you share your OTP here.",
        "We provide a job. You must purchase your own kit before starting.",
        "Send a scan of your voter ID in private chat.",
        "Transfer money into the guaranteed investment plan now.",
        "Earn daily by rating clips. Contact the team on WhatsApp.",
    ],
)
def test_actor_switch_and_reinforcing_signals(text):
    assert analyze(AnalysisRequest(text=text)).band == RiskBand.HIGH
