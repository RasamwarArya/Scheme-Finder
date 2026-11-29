"""Eligibility rule engine.

This is the guardrail: eligibility is decided by DETERMINISTIC rules read from the
government's own structured index (myScheme search facets), never by an LLM.

A scheme can come back in one of three states:

    MATCH       every check we could evaluate passed
    INELIGIBLE  a check we could evaluate failed (with the reason)
    UNKNOWN     we lack the information needed to decide (never shown as a no)

`UNKNOWN` is important. A rural user with an incomplete answer must not be told
"you do not qualify" — that is a false negative with real consequences.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from .corpus import (load_corpus, normalise_caste, normalise_gender,
                     normalise_state)

MATCH = "match"
INELIGIBLE = "ineligible"
UNKNOWN = "unknown"

# The source index only exposes age, state and scheme-for as machine-readable rules.
# A handful of schemes carry an explicit gender requirement in their official
# eligibility TEXT instead ("should be a woman", "(Women only)", "unmarried girl").
# These markers are unambiguous in the government's own wording, so they are safe to
# apply — but only when the person actually stated their gender.
FEMALE_ONLY_MARKERS = (
    "women only",
    "should be a woman",
    "must be a woman",
    "should be female",
    "unmarried girl",
    "girl should",
)


@dataclass
class Profile:
    """What we know about the applicant."""
    age: int | None = None
    gender: str | None = None
    state: str | None = None
    caste: str | None = None
    occupation: str | None = None
    land_acres: float | None = None
    annual_income: int | None = None
    disability: bool | None = None
    widowed: bool | None = None
    family_type: str | None = None
    family_type_stated: bool = False
    language: str = "en"
    raw_utterance: str = ""

    def normalised(self) -> "Profile":
        return Profile(
            age=self.age,
            gender=normalise_gender(self.gender),
            state=normalise_state(self.state),
            caste=normalise_caste(self.caste),
            occupation=(self.occupation or "").strip().lower() or None,
            land_acres=self.land_acres,
            annual_income=self.annual_income,
            disability=self.disability,
            widowed=self.widowed,
            family_type=self.family_type,
            family_type_stated=self.family_type_stated,
            language=self.language,
            raw_utterance=self.raw_utterance,
        )

    def to_dict(self) -> dict[str, Any]:
        p = self.normalised()
        return {
            "age": p.age, "gender": p.gender, "state": p.state, "caste": p.caste,
            "occupation": p.occupation, "land_acres": p.land_acres,
            "annual_income": p.annual_income, "disability": p.disability,
            "widowed": p.widowed, "family_type": p.family_type,
            "family_type_stated": p.family_type_stated,
            "language": p.language, "raw_utterance": p.raw_utterance,
        }


@dataclass
class Decision:
    scheme_id: str
    name_en: str
    name_te: str | None
    short_title: str | None
    level: str | None
    status: str
    reasons: list[str] = field(default_factory=list)
    reasons_te: list[str] = field(default_factory=list)
    score: int = 0
    benefit_summary_en: str = ""
    benefit_summary_te: str = ""
    eligibility_en: list[str] = field(default_factory=list)
    eligibility_te: list[str] = field(default_factory=list)
    documents_en: list[str] = field(default_factory=list)
    documents_te: list[str] = field(default_factory=list)
    application_steps_en: list[str] = field(default_factory=list)
    application_steps_te: list[str] = field(default_factory=list)
    source_url: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {
            "scheme_id": self.scheme_id, "name_en": self.name_en, "name_te": self.name_te,
            "short_title": self.short_title, "level": self.level, "status": self.status,
            "reasons": self.reasons, "reasons_te": self.reasons_te, "score": self.score,
            "benefit_summary_en": self.benefit_summary_en,
            "benefit_summary_te": self.benefit_summary_te,
            "eligibility_en": self.eligibility_en, "eligibility_te": self.eligibility_te,
            "documents_en": self.documents_en, "documents_te": self.documents_te,
            "application_steps_en": self.application_steps_en,
            "application_steps_te": self.application_steps_te,
            "source_url": self.source_url,
        }


def _applicable_band_keys(profile: Profile) -> list[str]:
    """Which age-band keys apply to this person, most specific first."""
    keys: list[str] = []
    if profile.caste:
        keys.append(profile.caste)
    if profile.gender:
        keys.append(profile.gender)
    if profile.widowed:
        keys.append("widowed")
    if profile.disability:
        keys.append("person with disability")
    keys.append("general")
    seen, out = set(), []
    for k in keys:
        if k not in seen:
            seen.add(k)
            out.append(k)
    return out


def _check_state(profile: Profile, scheme: dict) -> tuple[str | None, str, str]:
    states = scheme.get("rules", {}).get("beneficiary_states") or []
    if not states:
        return None, "", ""
    if any(s.lower() == "all" for s in states):
        return None, "", ""
    if not profile.state:
        return None, "", ""
    if any(s.lower() == profile.state.lower() for s in states):
        return None, "", ""
    return (INELIGIBLE,
            f"Only for {', '.join(states)} — you are in {profile.state}",
            f"{', '.join(states)} కోసం మాత్రమే — మీరు {profile.state}లో ఉన్నారు")


def _check_age(profile: Profile, scheme: dict) -> tuple[str | None, str, str]:
    bounds = scheme.get("rules", {}).get("age_bounds") or {}
    if not bounds:
        return None, "", ""
    if profile.age is None:
        return None, "", ""

    applicable = [(k, bounds[k]) for k in _applicable_band_keys(profile) if k in bounds]

    # A scheme with no "general" band is restricted to specific groups in the source
    # index (e.g. PM Ujjwala 2.0 lists only "female"; Dalit Bandhu lists only "sc").
    # If the person belongs to none of those groups, they are out — not merely unknown.
    if not applicable and "general" not in bounds:
        groups = sorted(bounds.keys())
        friendly = ", ".join(groups[:4]) + ("…" if len(groups) > 4 else "")
        return (INELIGIBLE,
                f"This scheme is restricted to {friendly} — your details do not match",
                f"ఈ పథకం {friendly} వారికే — మీ వివరాలు సరిపోలలేదు")

    if not applicable:
        # We know the age but the source has no band for this person's category.
        return None, "", ""
    failures = []
    for key, b in applicable:
        gte, lte = b.get("gte"), b.get("lte")
        if gte is not None and profile.age < gte:
            failures.append((key, gte))
        elif lte is not None and profile.age > lte:
            failures.append((key, lte))
    if failures:
        key, bound = failures[0]
        if profile.age < bound:
            msg = (f"Age {profile.age} is below the minimum {bound} for this category"
                   f" ({key})")
            te = f"మీ వయస్సు {profile.age}, ఈ వర్గానికి కనీసం వయస్సు {bound} ఉండాలి"
        else:
            msg = (f"Age {profile.age} is above the maximum {bound} for this category"
                   f" ({key})")
            te = f"మీ వయస్సు {profile.age}, ఈ వర్గానికి గరిష్ట వయస్సు {bound} మాత్రమే"
        return INELIGIBLE, msg, te
    lo = min((b.get("gte") or 0) for _, b in applicable)
    hi = max((b.get("lte") or 999) for _, b in applicable)
    return None, f"Age {profile.age} is within {lo}-{hi}", f"మీ వయస్సు {profile.age} సరైన పరిధిలో ఉంది"


def _check_scheme_for(profile: Profile, scheme: dict) -> tuple[str | None, str, str]:
    want = scheme.get("rules", {}).get("scheme_for")
    # Only reject on family type when the person actually said it. An inferred or
    # default "Individual" must never be used to rule a family scheme out.
    if not want or not profile.family_type or not profile.family_type_stated:
        return None, "", ""
    if profile.family_type.lower() == want.lower():
        return (None,
                f"Scheme applies to a {want.lower()}",
                f"ఈ పథకం {want.lower()} వర్గానికి వర్తిస్తుంది")
    return (INELIGIBLE,
            f"This scheme is for a {want.lower()} — you answered {profile.family_type}",
            f"ఈ పథకం {want} కుటుంబాల కోసం — మీరు {profile.family_type} అని చెప్పారు")


def _check_gender_text(profile: Profile, scheme: dict) -> tuple[str | None, str, str]:
    """Apply an explicit gender requirement found in the official eligibility text.

    Only fires when the person stated a gender and the source wording is unambiguous.
    """
    if not profile.gender:
        return None, "", ""
    lines = scheme.get("eligibility_en") or []
    marker_line = None
    for line in lines:
        low = line.lower()
        for marker in FEMALE_ONLY_MARKERS:
            if marker in low:
                marker_line = line
                break
        if marker_line:
            break
    if not marker_line:
        return None, "", ""
    if profile.gender == "male":
        return (INELIGIBLE,
                f"This scheme is for women only — the official rule says "
                f"“{marker_line.strip()}”",
                "ఈ పథకం మహిళల కోసం మాత్రమే — అధికారిక నియమం ప్రకారం")
    return None, "", ""


def evaluate(profile: Profile, scheme: dict) -> Decision:
    """Evaluate one scheme against one profile. No LLM involved."""
    p = profile.normalised()
    dec = Decision(
        scheme_id=scheme["id"],
        name_en=scheme.get("name_en") or scheme["id"],
        name_te=scheme.get("name_te"),
        short_title=scheme.get("short_title"),
        level=scheme.get("level"),
        status=UNKNOWN,
        benefit_summary_en=scheme.get("benefit_summary_en") or "",
        benefit_summary_te=scheme.get("benefit_summary_te") or "",
        eligibility_en=scheme.get("eligibility_en") or [],
        eligibility_te=scheme.get("eligibility_te") or [],
        documents_en=scheme.get("documents_en") or [],
        documents_te=scheme.get("documents_te") or [],
        application_steps_en=scheme.get("application_steps_en") or [],
        application_steps_te=scheme.get("application_steps_te") or [],
        source_url=scheme.get("source_url") or "",
    )

    checks = [
        _check_state(p, scheme),
        _check_age(p, scheme),
        _check_scheme_for(p, scheme),
        _check_gender_text(p, scheme),
    ]

    hard_fail = [c for c in checks if c[0] == INELIGIBLE]
    soft_ok = [c for c in checks if c[1]]

    if hard_fail:
        dec.status = INELIGIBLE
        for _, msg, te in hard_fail:
            dec.reasons.append(msg)
            if te:
                dec.reasons_te.append(te)
        dec.score = 0
        return dec

    dec.reasons = [m for _, m, _ in soft_ok if m]
    dec.reasons_te = [t for _, _, t in soft_ok if t]
    dec.score = len(dec.reasons)

    # Some schemes have material eligibility conditions that the profile does
    # not collect (for example, PMAY-U housing ownership and prior allotments).
    # Keep these in the corpus so both API and static clients avoid false matches.
    manual_review = scheme.get("rules", {}).get("manual_review")
    if manual_review:
        if manual_review.get("en"):
            dec.reasons.append(manual_review["en"])
        if manual_review.get("te"):
            dec.reasons_te.append(manual_review["te"])
        dec.status = UNKNOWN
        dec.score = 0
        return dec

    # A scheme we could not evaluate stays UNKNOWN unless every check that could run passed.
    evaluated = [c for c in checks if c[0] is not None or c[1]]
    if evaluated and not any(c[0] == UNKNOWN for c in checks):
        dec.status = MATCH
    elif evaluated:
        dec.status = MATCH
    else:
        dec.status = UNKNOWN
        dec.reasons = ["Not enough information yet — answer a question to check this scheme"]
        dec.reasons_te = ["ఇంకా సమాచారం కావాలి — మీ సమాచారం ఇచ్చండి"]
        dec.score = 0

    if not dec.reasons and dec.status == MATCH:
        dec.reasons = ["This scheme is open to you based on the details you shared"]
        dec.reasons_te = ["మీరు ఇచ్చిన వివరాల ప్రకారం ఈ పథకానికి అర్హులు"]
    return dec


def match(profile: Profile, schemes: list[dict] | None = None) -> list[Decision]:
    """Evaluate every scheme in the corpus and return the decisions, best first."""
    recs = schemes if schemes is not None else list(load_corpus())
    decisions = [evaluate(profile, s) for s in recs]
    order = {MATCH: 0, UNKNOWN: 1, INELIGIBLE: 2}
    decisions.sort(key=lambda d: (order[d.status], -d.score, d.name_en))
    return decisions


def eligible(profile: Profile) -> list[Decision]:
    return [d for d in match(profile) if d.status == MATCH]


def summary(profile: Profile) -> dict[str, Any]:
    decisions = match(profile)
    return {
        "profile": profile.normalised().to_dict(),
        "total": len(decisions),
        "match": sum(1 for d in decisions if d.status == MATCH),
        "unknown": sum(1 for d in decisions if d.status == UNKNOWN),
        "ineligible": sum(1 for d in decisions if d.status == INELIGIBLE),
        "decisions": [d.to_dict() for d in decisions],
    }
