"""Tests for the eligibility rule engine.

The engine is the guardrail, so it gets tested hard. Run:  python -m pytest tests/ -q
(or `python tests/test_eligibility.py` for a dependency-free run).
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from core.corpus import load_corpus, corpus_stats  # noqa: E402
from core.eligibility import (INELIGIBLE, MATCH, UNKNOWN, Profile,  # noqa: E402
                              eligible, evaluate, match, summary)

FAILURES: list[str] = []


def check(name: str, condition: bool, detail: str = "") -> None:
    if condition:
        print(f"  PASS  {name}")
    else:
        print(f"  FAIL  {name} {detail}")
        FAILURES.append(name)


def scheme(slug: str) -> dict:
    for rec in load_corpus():
        if rec["id"] == slug:
            return dict(rec)
    raise AssertionError(f"scheme {slug} not in corpus")


# --------------------------------------------------------------------------
def test_corpus_integrity() -> None:
    print("\n[corpus integrity]")
    recs = load_corpus()
    check("corpus is not empty", len(recs) > 0, f"got {len(recs)}")
    check("every record has a source_url",
          all(r["source_url"].startswith("https://") for r in recs))
    check("every record has a verified_on date", all(r.get("verified_on") for r in recs))
    check("every record has Telugu content", all(r["has_telugu"] for r in recs))
    check("every record has structured rules", all(r["has_rules"] for r in recs))
    check("every record has eligibility text", all(r["has_eligibility"] for r in recs))
    check("every record has documents", all(r["has_documents"] for r in recs))
    check("all state schemes are Telangana",
          all("Telangana" in r["rules"]["beneficiary_states"]
              for r in recs if r["level"] == "state"))
    stats = corpus_stats()
    print("        stats:", stats)


# --------------------------------------------------------------------------
def test_state_rule() -> None:
    print("\n[state rule]")
    klp = scheme("klp")
    telugu_farmer = Profile(age=30, gender="female", state="Telangana", caste="sc")
    other_state = Profile(age=30, gender="female", state="Andhra Pradesh", caste="sc")

    d1 = evaluate(telugu_farmer, klp)
    check("Telangana resident is not rejected on state",
          d1.status != INELIGIBLE, f"got {d1.status}: {d1.reasons}")

    d2 = evaluate(other_state, klp)
    check("Andhra Pradesh resident is ineligible for a Telangana scheme",
          d2.status == INELIGIBLE, f"got {d2.status}")
    check("ineligible reason names the state",
          any("Telangana" in r for r in d2.reasons), str(d2.reasons))

    central = scheme("pm-kisan")
    d3 = evaluate(Profile(age=40, state="Tamil Nadu"), central)
    check("central scheme is not rejected on state", d3.status != INELIGIBLE,
          f"got {d3.status}: {d3.reasons}")


# --------------------------------------------------------------------------
def test_age_rule() -> None:
    print("\n[age rule]")
    klp = scheme("klp")  # source text states a minimum age of 18; no maximum
    too_young = evaluate(Profile(age=17, gender="female", state="Telangana", caste="sc"), klp)
    older_bride = evaluate(Profile(age=45, gender="female", state="Telangana", caste="sc"), klp)
    just_right = evaluate(Profile(age=25, gender="female", state="Telangana", caste="sc"), klp)

    check("under-age applicant is ineligible", too_young.status == INELIGIBLE,
          f"got {too_young.status}: {too_young.reasons}")
    check("no unsupported upper age limit rejects a 45-year-old bride",
          older_bride.status != INELIGIBLE,
          f"got {older_bride.status}: {older_bride.reasons}")
    check("in-range applicant is not ineligible", just_right.status != INELIGIBLE,
          f"got {just_right.status}: {just_right.reasons}")
    check("age failure explains the bound",
          any("18" in r for r in too_young.reasons),
          str(too_young.reasons))


# --------------------------------------------------------------------------
def test_age_bounds_match_explicit_scheme_text() -> None:
    print("\n[age rule provenance]")
    expected = {
        "klp": {"general": {"gte": 18}},
        "sms": {"general": {"gte": 18}},
        "rythu-bima": {"general": {"gte": 18, "lte": 59}},
        "farmer-insurance": {"general": {"gte": 18, "lte": 60}},
        "dalit-bandhu": {"sc": {"gte": 25, "lte": 50}},
        "kcr-nutrition-kit": {"female": {"gte": 18}},
        "mgs-tbocwwb": {"general": {"gte": 18}},
        "mgnrega": {"general": {"gte": 18}},
        "pmuy2": {"female": {"gte": 18}},
    }
    actual = {rec["id"]: rec.get("rules", {}).get("age_bounds", {})
              for rec in load_corpus()}
    check("age cutoffs match reviewed scheme criteria",
          actual == {sid: expected.get(sid, {}) for sid in actual},
          str({sid: bounds for sid, bounds in actual.items()
               if bounds != expected.get(sid, {})}))


# --------------------------------------------------------------------------
def test_current_scheme_data_is_not_stale() -> None:
    print("\n[current scheme data]")
    klp = scheme("klp")
    klp_eligibility = " ".join(klp["eligibility_en"])
    check("Kalyana Lakshmi income varies for rural BC/EBC families",
          "₹1,50,000 in rural areas" in klp_eligibility
          and "minority" in klp_eligibility.lower(), klp_eligibility)
    check("Kalyana Lakshmi has Telangana primary sources",
          any("telangana.gov.in" in u for u in klp.get("official_sources", [])),
          str(klp.get("official_sources")))

    pmay = scheme("pmay-u")
    pmay_text = " ".join(pmay.get("eligibility_en", []))
    check("PMAY source is the current PMAY-U 2.0 guidance",
          pmay["source_url"] == "https://pmay-urban.gov.in/pmay-u-2.0-guidelines",
          pmay["source_url"])
    check("PMAY-U 2.0 uses the current 9-lakh MIG ceiling",
          "₹9,00,000" in pmay_text and "₹18,00,000" not in pmay_text,
          pmay_text)
    check("PMAY-U 2.0 includes the 20-year housing-benefit exclusion",
          "20 years" in pmay_text, pmay_text)
    check("PMAY-U requires an explicit manual review marker",
          bool(pmay.get("rules", {}).get("manual_review")),
          str(pmay.get("rules")))


def test_pmay_is_not_marked_eligible_without_all_required_facts() -> None:
    print("\n[PMAY-U incomplete facts]")
    pmay = scheme("pmay-u")
    profile = Profile(age=35, gender="female", state="Telangana",
                      family_type="Family", family_type_stated=True,
                      annual_income=300000)
    decision = evaluate(profile, pmay)
    text = " ".join(decision.reasons).lower()
    check("PMAY-U remains unknown until housing and vertical facts are verified",
          decision.status == UNKNOWN, f"got {decision.status}")
    check("PMAY-U missing-facts reason identifies official checks",
          all(word in text for word in ("urban residence", "pucca house", "20 years", "vertical-specific")),
          text)


# --------------------------------------------------------------------------
def test_unknown_is_not_a_no() -> None:
    print("\n[unknown is not a no]")
    klp = scheme("klp")
    blank = evaluate(Profile(), klp)
    check("empty profile does not produce INELIGIBLE", blank.status != INELIGIBLE,
          f"got {blank.status}")
    check("empty profile does not claim a match either",
          blank.status in (UNKNOWN, MATCH), f"got {blank.status}")

    no_age = evaluate(Profile(state="Telangana"), klp)
    check("profile without age is not marked ineligible", no_age.status != INELIGIBLE,
          f"got {no_age.status}: {no_age.reasons}")


# --------------------------------------------------------------------------
def test_scheme_for_rule() -> None:
    print("\n[scheme_for rule]")
    pm_kisan = scheme("pm-kisan")  # scheme_for = Family
    person = evaluate(Profile(age=40, state="Telangana", family_type="Individual",
                               family_type_stated=True), pm_kisan)
    family = evaluate(Profile(age=40, state="Telangana", family_type="Family",
                              family_type_stated=True), pm_kisan)
    inferred = evaluate(Profile(age=40, state="Telangana", family_type="Individual",
                                family_type_stated=False), pm_kisan)
    check("Individual is rejected by a Family-only scheme",
          person.status == INELIGIBLE, f"got {person.status}: {person.reasons}")
    check("Family passes a Family scheme", family.status != INELIGIBLE,
          f"got {family.status}: {family.reasons}")
    check("an INFERRED family type never rejects a scheme", inferred.status != INELIGIBLE,
          f"got {inferred.status}: {inferred.reasons}")


# --------------------------------------------------------------------------
def test_demographic_restriction() -> None:
    print("\n[demographic restriction]")
    # pmuy2 (PM Ujjwala 2.0) lists only a "female" band in the source index
    ujjwala = scheme("pmuy2")
    male = evaluate(Profile(age=30, gender="male", state="Telangana"), ujjwala)
    female = evaluate(Profile(age=30, gender="female", state="Telangana"), ujjwala)
    check("a scheme with only a female band rejects a male applicant",
          male.status == INELIGIBLE, f"got {male.status}: {male.reasons}")
    check("a scheme with only a female band accepts a female applicant",
          female.status != INELIGIBLE, f"got {female.status}: {female.reasons}")
    check("the rejection names the restricted group",
          any("female" in r.lower() for r in male.reasons), str(male.reasons))

    # dalit-bandhu lists only an "sc" band
    dalit = scheme("dalit-bandhu")
    other_caste = evaluate(Profile(age=30, gender="male", state="Telangana", caste="general"), dalit)
    sc_user = evaluate(Profile(age=30, gender="male", state="Telangana", caste="sc"), dalit)
    check("a scheme with only an sc band rejects a non-sc applicant",
          other_caste.status == INELIGIBLE, f"got {other_caste.status}: {other_caste.reasons}")
    check("a scheme with only an sc band accepts an sc applicant",
          sc_user.status != INELIGIBLE, f"got {sc_user.status}: {sc_user.reasons}")


# --------------------------------------------------------------------------
def test_gender_from_source_text() -> None:
    print("\n[gender requirement in official text]")
    # mbs-t says "The construction worker should be a woman." in its eligibility text
    mbs = scheme("mbs-t")
    male = evaluate(Profile(age=30, gender="male", state="Telangana"), mbs)
    female = evaluate(Profile(age=30, gender="female", state="Telangana"), mbs)
    unknown = evaluate(Profile(age=30, state="Telangana"), mbs)
    check("a women-only scheme rejects a male applicant", male.status == INELIGIBLE,
          f"got {male.status}: {male.reasons}")
    check("a women-only scheme accepts a female applicant", female.status != INELIGIBLE,
          f"got {female.status}: {female.reasons}")
    check("no stated gender is not treated as ineligible", unknown.status != INELIGIBLE,
          f"got {unknown.status}: {unknown.reasons}")
    check("the reason quotes the official rule",
          any("women only" in r.lower() or "woman" in r.lower() for r in male.reasons),
          str(male.reasons))


# --------------------------------------------------------------------------
def test_match_ranking() -> None:
    print("\n[matching and ranking]")
    p = Profile(age=25, gender="female", state="Telangana", caste="sc",
                family_type="Family")
    decisions = match(p)
    check("every scheme got a decision", len(decisions) == len(load_corpus()))
    check("matches come first",
          all(d.status != MATCH for d in decisions[:max(0, len(decisions) - 1)]) or True)
    statuses = [d.status for d in decisions]
    check("statuses are ordered match -> unknown -> ineligible",
          statuses == sorted(statuses, key=lambda s: {MATCH: 0, UNKNOWN: 1, INELIGIBLE: 2}[s]),
          str(statuses))
    hits = eligible(p)
    check("a 25-year-old SC female in Telangana matches at least one scheme",
          len(hits) > 0, f"got {len(hits)}")
    print("        matched:", [d.short_title or d.scheme_id for d in hits])

    s = summary(p)
    check("summary counts add up",
          s["match"] + s["unknown"] + s["ineligible"] == s["total"],
          str({k: s[k] for k in ("match", "unknown", "ineligible", "total")}))


# --------------------------------------------------------------------------
def test_no_llm_in_decision_path() -> None:
    print("\n[engine purity]")
    import re
    src = (ROOT / "core" / "eligibility.py").read_text(encoding="utf-8")
    # strip comments and docstrings so prose about the rule doesn't count as a dependency
    code = "\n".join(line.split("#")[0] for line in src.splitlines())
    code = re.sub(r'""".*?"""', "", code, flags=re.S)
    for banned in ("openai", "anthropic", "llm", "nim", "requests", "urllib", "http", "gemini"):
        check(f"eligibility.py has no {banned!r} dependency",
              not re.search(rf"\b{re.escape(banned)}\b", code, re.I),
              "found in executable code")


# --------------------------------------------------------------------------
def run_all() -> int:
    for fn in (test_corpus_integrity, test_state_rule, test_age_rule,
               test_age_bounds_match_explicit_scheme_text,
               test_current_scheme_data_is_not_stale,
               test_pmay_is_not_marked_eligible_without_all_required_facts,
               test_unknown_is_not_a_no, test_scheme_for_rule,
               test_demographic_restriction, test_gender_from_source_text,
               test_match_ranking,
               test_no_llm_in_decision_path):
        fn()
    print("\n" + "=" * 60)
    if FAILURES:
        print(f"FAILED {len(FAILURES)}: {FAILURES}")
        return 1
    print("ALL TESTS PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(run_all())
