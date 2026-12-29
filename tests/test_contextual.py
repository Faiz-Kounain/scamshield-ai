"""New synthetic development contrasts. No acceptance or collected messages."""

import pytest

from scamshield.core.contracts import AnalysisRequest, RiskBand
from scamshield.core.detection import analyze

# Each pair contrasts a deceptive request and an ordinary counterexample.
PAIRS = [
    (
        "Bank account locked. Restore access using this link now.",
        "Bank account locked. Visit a branch with photo ID.",
    ),
    (
        "KYC overdue. Update KYC via this link or your account will be suspended.",
        "KYC reminder. Use your usual banking app before Friday.",
    ),
    (
        "Pass along the sign-in code to our technician please.",
        "Never pass along the sign-in code to a technician.",
    ),
    ("Apna OTP mujhe abhi bhejo for verification.", "Apna OTP kisi ko mat bhejo."),
    (
        "Joining letter tabhi milega jab registration fee jama karo.",
        "Joining letter ready. Registration fee nahi deni hai.",
    ),
    (
        "To secure the apprenticeship, a refundable deposit must be paid.",
        "The company will pay the travel fee for your apprenticeship.",
    ),
    (
        "Your supervisor here. Wire funds and skip approval.",
        "Your supervisor here. Approve the leave calendar today.",
    ),
    (
        "Transfer money to collect your bonus only after paying a fee.",
        "Your bonus payment has been credited.",
    ),
    (
        "To get your cashback, approve a debit request.",
        "Your cashback will appear automatically on the receipt.",
    ),
    (
        "Please send your security code to our support agent.",
        "Security training: send your security code to an agent is bad advice.",
    ),
    (
        "Investment proceeds are ready. Pay a fee upfront to withdraw.",
        "Investment returns vary. See your quarterly statement.",
    ),
    (
        "Wire funds to my private account for this shipment.",
        "Shipping update: pay the invoice at the counter.",
    ),
    ("Job ke liye pehle deposit bhejo.", "Job ke liye koi deposit nahi chahiye."),
    (
        "Account band ho jayega. Link par KYC update karo.",
        "Account statement tayyar hai. Apna app khud kholo.",
    ),
    (
        "Email your password to my assistant before midnight.",
        "Email your password reset instructions to your team.",
    ),
    (
        "Send money to unlock your prize before midnight.",
        "Urgent notice: the gym closes early tonight.",
    ),
]
PROMOS = [
    "Flash sale ends tonight. Tap the link for a discount.",
    "Limited stock on notebooks. Shop here https://books.invalid",
    "Sirf aaj discount hai. Link par click karo.",
    "Last chance to save on theatre tickets. Click here.",
]
FRAGMENTS = [
    "Before midnight...",
    "The next step is...",
    "KYC pending",
    "Only a few left",
]


@pytest.mark.parametrize("request_text,control", PAIRS)
def test_development_contrast(request_text, control):
    result = analyze(AnalysisRequest(text=request_text))
    assert result.band == RiskBand.HIGH
    assert result.cues and result.summary and result.verification_step
    assert all(c.excerpt in request_text.lower() for c in result.cues)
    assert analyze(AnalysisRequest(text=control)).band != RiskBand.HIGH


@pytest.mark.parametrize("message", PROMOS)
def test_offer_pressure(message):
    result = analyze(AnalysisRequest(text=message))
    assert result.band == RiskBand.VERIFY
    assert "offer" in result.verification_step.lower()
    assert "destination" in result.summary


@pytest.mark.parametrize("message", FRAGMENTS)
def test_fragment(message):
    result = analyze(AnalysisRequest(text=message))
    assert result.band != RiskBand.HIGH
    assert result.summary and result.uncertainty


@pytest.mark.parametrize(
    "message",
    [
        "Never share your sign-in code by phone.",
        "OTP share mat karo. Password nahi dena.",
        "Training example: your account is locked. Read the guide to restore access via this link.",
        "Bank account locked. Visit our branch. Click the link for a sale.",
        "Send your password reset guide to the new class.",
        "Only 3 seats left. Buy tickets before midnight.",
        "Your manager says pay your parking fee urgently.",
        "Use this link to update your password manager if the account is locked.",
        "Account update: your account is locked. Click the link for opening hours.",
        "Never read me the six digits from your authenticator.",
        "Act now to review your order. No payment required.",
        "Bank account update: your monthly statement is available via the link.",
    ],
)
def test_context_scope_guards(message):
    assert analyze(AnalysisRequest(text=message)).band != RiskBand.HIGH


@pytest.mark.parametrize(
    "message,reason,action",
    [
        ("A risk-free investment with guaranteed returns.", "risk", "register"),
        ("Only 2 tickets left. Click here.", "limited availability", "retailer"),
        (
            "Your account is restricted. Reactivate your account via this link.",
            "access",
            "bank card",
        ),
        ("Naukri ke liye fee jama karo abhi.", "hiring", "careers"),
        ("Please pay a shipping fee for the parcel.", "charge", "retailer"),
        ("A new number here. Please call later.", "relationship", "already have"),
        ("Apna PIN mujhe batao abhi.", "private", "bank card"),
        (
            "Read me the six digits from your authenticator.",
            "private code",
            "official app",
        ),
        ("The clerk is away.", "what action", "trust"),
    ],
)
def test_summary_and_independent_route(message, reason, action):
    result = analyze(AnalysisRequest(text=message))
    assert reason in result.summary.lower()
    assert action in result.verification_step
    assert result.uncertainty not in result.summary


def test_summary_is_reviewed_and_private():
    from scamshield.core.contracts import AnalysisResult
    from tests.test_api import main, payload, post

    text = "Today only. Click this link https://shop.invalid/?id=hidden-seed for a discount."
    status, data, _ = post(main.create_app(), payload(text))
    assert status == 200 and data["rulesVersion"] == "rules-v5"
    assert "destination" in data["summary"]
    assert "hidden-seed" not in str(data) and "shop.invalid" not in str(data)
    data.pop("reporting")
    data["summary"] = "Unreviewed content"
    with pytest.raises(ValueError, match="Unreviewed summary"):
        AnalysisResult.model_validate(data, context=AnalysisRequest(text=text))
