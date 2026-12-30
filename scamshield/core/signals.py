"""Extract reviewed signals from masked prose, retaining the matched spelling."""

import re
from dataclasses import dataclass
from enum import Enum, auto

from .conditions import incidental_cost
from .cues import FORMS, evidence_pattern
from .cues import CueId as C

_PATTERNS = {key: evidence_pattern(key) for key in FORMS}
_QUOTES = re.compile(r"""“[^”]*”|"[^"]*"|(?<!\w)'[^']*'(?!\w)|‘[^’]*’""")
_BREAK = re.compile(
    r"[!?;।\n]+|\.(?=\s|$)|\b(?:but|however|instead|lekin|magar)\b|लेकिन|मगर"
)
_BLOCK = re.compile(
    r"\b(?:never|avoid sending|avoid sharing|avoid paying|do not (?!tell (?:anyone|others|anybody)\b|call|inform|contact)|don't (?!tell (?:anyone|others|anybody)\b|call|inform|contact)|"
    r"(?:do not|don\'t) tell [^.;!?]{0,42}(?:password|otp|pin|code)|should not|shouldn't|must not|mustn't (?!know)|not required|no need|not needed|not necessary|"
    r"refuse to|scammers?|fraudsters?|fraud alert|beware|warning|scam example|security (?:lesson|training)|"
    r"training example|practice question|quiz|example|for example|what if|suppose|imagine|hypothetical|"
    r"should (?:we|i|you)|is it (?:safe|ok)|if (?:i|someone|anyone|they)|did you|have you|is a scam|(?:tell|let) (?:me|us) (?:know )?(?:if|whether)|why did|who would|would you ever|"
    r"mat|nahi|nahin|na (?:bhej\w*|dena|karo|batao)|mana hai|zaroorat nahi)\b|"
    r"(?:मत |नहीं|कभी न|न (?:भेज|बत|कर|दे|डाल|दिखा)|मना है|सावधान|उदाहरण|चेतावनी|यदि कोई|अगर कोई)"
)
_PAST = re.compile(
    r"\b(?:already (?:paid|sent|transferred|shared)|(?:payment|transfer|transaction|deposit|fee|purchase|order|invoice) "
    r"(?:has been |was |is )?(?:posted|settled|received|completed|paid|cleared|waived|credited|refunded)|"
    r"receipt (?:includes|for)|you (?:paid|sent|shared|transferred)|we (?:received|returned)|was paid|has been paid|"
    r"waived|optional purchase|fee waiver|direct deposit|at our expense|chuk gaya)\b|भुगतान हो गया|जमा हो गया"
)
_SWITCH = re.compile(
    r"(?:,|\b(?:if|once|after|when) you\b)(?=\s*(?:please )?(?:approve|accept|authorize|scan|send|share|pay|transfer|enter|buy|upload)\b)"
)
_PROVIDER = re.compile(
    r"\b(?:we|i|they|company|employer|agency|firm|recruiter|bank|provider|service|system|vendor|office|team) (?:will |shall |can |must |have to )?"
    r"(?:send|pay|wire|transfer|buy|cover|provide|purchase|share|give|order|reimburse)\b|"
    r"\b(?:paid by (?:us|the company)|will pay you|we cover|we supply|we provide|hum denge)\b|"
    r"कंपनी देगी|हम भुगतान करेंगे"
)
_SELF = re.compile(
    r"\b(?:your own|my own|own device|on your device|own app|official app|bookmarked|your personal account|"
    r"registered account|usual account|khud|apne paas)\b|खुद|स्वयं|अपने ऐप"
)
_PUBLIC = re.compile(
    r"\b(?:postal code|source code|reset (?:link|guide|instructions)|policy|guidelines|training material|"
    r"manager software|password (?:security|manager|reset|requirements|rules|format|strength|tips)|"
    r"(?:otp|pin|password|passcode) (?:guide|policy|example|instructions|screen|field|settings)|"
    r"redacted|masked|workshop|sandbox)\b"
)
_AMOUNT = re.compile(
    r"(?:[$₹€£]|\b(?:inr|usd|rs)\.?)\s*(?:\d+|\[code\])|\d+\s*(?:rupees|dollars|रुपये)"
)
_CLAIM = re.compile(
    r"\b(?:i am|i'm|this is|from|here|speaking|your|our|office|main|hun|hu|bol raha)\b|हूँ|हूं|कार्यालय"
)
_NEGATED = re.compile(
    r"\b(?:no|not|cannot|won't|without)\s+(?:an? |any |further |upfront |processing |joining |registration |more )?(?:scan|transfer|payment|charge|fee|fees|deposit|purchase|sharing|access|need|change|send|pay|buy|share|give|approve|disclose|sign)\b"
)


class Actor(Enum):
    ADDRESSEE = auto()
    PROVIDER = auto()
    SELF_SERVICE = auto()


@dataclass(frozen=True)
class Hit:
    key: C
    phrase: str
    start: int
    end: int


@dataclass(frozen=True)
class Frame:
    hits: dict[C, Hit]
    actor: Actor
    authority: bool
    amount: bool
    incidental: bool
    public: bool
    routine: bool
    start: int
    end: int

    def has(self, *keys: C) -> bool:
        return all(k in self.hits for k in keys)

    def any(self, *keys: C) -> bool:
        return any(k in self.hits for k in keys)

    def near(self, a: C, b: C, distance: int = 72) -> bool:
        return (
            self.has(a, b) and abs(self.hits[a].start - self.hits[b].start) <= distance
        )

    def before(self, a: C, b: C) -> bool:
        return self.has(a, b) and self.hits[a].end <= self.hits[b].start


def _frame(source: str, offset: int) -> Frame:
    text = source.lower().replace("’", "'")
    actor = (
        Actor.PROVIDER
        if _PROVIDER.search(text)
        else Actor.SELF_SERVICE
        if _SELF.search(text)
        else Actor.ADDRESSEE
    )
    hits = {}
    lower = source.lower()
    for key, pattern in _PATTERNS.items():
        match = pattern.search(lower)
        if match:
            a, b = match.span()
            phrase = source[a:b]
            # Case conversion can change character counts. Never return a
            # non-vocabulary slice, even for unusual Unicode casing.
            if phrase.lower() in FORMS[key]:
                hits[key] = Hit(key, phrase, offset + a, offset + b)
    return Frame(
        hits,
        actor,
        C.CTX_AUTHORITY in hits and bool(_CLAIM.search(text)),
        bool(_AMOUNT.search(text)),
        incidental_cost(text),
        bool(_PUBLIC.search(text)),
        bool(
            re.search(
                r"\b(?:monthly|routine|recurring|reminder|bill due|as usual|regular|payroll|scheduled|standing order)\b",
                text,
            )
        ),
        offset,
        offset + len(source),
    )


def scope(masked: str) -> tuple[str, list[Frame | None]]:
    """A barrier prevents transfer of context across protective statements.

    Masked identifiers, tags, quotes and destinations cannot supply a cue.
    Preserve sentence breaks for scope even though evidence folds whitespace.
    """
    source = re.sub(r"(?i)https?://\S+|www\.\S+", "[url]", masked)
    source = re.sub(r"\S*@\S*|<[^>]*>", "[opaque]", source)
    source = _QUOTES.sub(" [quoted] ", source)
    source = re.sub(r"[^\S\n]+", " ", source)
    frames: list[Frame | None] = []
    active = []
    start = 0
    for stop in [*_BREAK.finditer(source), None]:
        end = stop.start() if stop else len(source)
        part = source[start:end]
        text = part.lower().replace("’", "'")
        if part.strip():
            if _BLOCK.search(text) or _PAST.search(text) or _NEGATED.search(text):
                frames.append(None)
                active.append("warning")
            else:
                # Split a change in payer only after checking the entire
                # warning. A comma can also continue a list of prohibitions.
                payer = _PROVIDER.search(text)
                shift = _SWITCH.search(text, payer.end()) if payer else None
                if shift:
                    frames.append(_frame(part[: shift.start()], start))
                    active.append("warning")
                    part = part[shift.end() :]
                    start += shift.end()
                frame = _frame(part, start)
                frames.append(frame)
                active.append("warning" if frame.actor == Actor.PROVIDER else part)
        start = stop.end() if stop else end
    return ". ".join(active), frames
