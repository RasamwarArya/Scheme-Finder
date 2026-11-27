"""Streamlit interface for Scheme Finder.

Three tabs: Ask (voice or text), Results, and About the data.
The matching always goes through the deterministic rule engine; the LLM is used only
to read a free-text utterance into a profile and to re-word verified facts.
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import streamlit as st  # noqa: E402

from core import llm, speech  # noqa: E402
from core.corpus import corpus_stats, get_scheme  # noqa: E402
from core.eligibility import MATCH, Profile, match, summary  # noqa: E402

st.set_page_config(
    page_title="Scheme Finder",
    page_icon="🇮🇳",
    layout="wide",
    initial_sidebar_state="expanded",
)

STATE_KEY = "sf_state"
if STATE_KEY not in st.session_state:
    st.session_state[STATE_KEY] = {"profile": None, "utterance": "", "decisions": []}


def current_profile() -> Profile:
    return st.session_state[STATE_KEY]["profile"] or Profile()


def run_match(p: Profile) -> None:
    st.session_state[STATE_KEY]["decisions"] = match(p)


with st.sidebar:
    st.markdown("## 🇮🇳 Scheme Finder")
    st.caption("AI Scheme Finder for Rural and Low-Literacy Users")
    st.divider()
    lang = st.radio("Language / భాష", ["English", "తెలుగు"], horizontal=True)
    st.session_state[STATE_KEY]["lang"] = "te" if lang == "తెలుగు" else "en"

    stats = corpus_stats()
    st.divider()
    st.caption(f"Corpus: {stats['total']} schemes · {stats['telugu']} with Telugu")
    st.caption(f"Verified: {stats['verified_on']}")
    st.divider()
    st.caption("Educational project. Not a government service.")
    st.caption("Always confirm on the official portal.")

if st.session_state[STATE_KEY]["lang"] == "te":
    st.markdown("### 🎤 మీ పథకాలను కనుగొనండి")
    st.markdown("మీరు మాట్లాడండి లేదా టైప్ చేయండి.")
    utter_label = "మీ వివరాలు"
    btn_label = "నా పథకాలను కనుగొనండి"
    samples = [
        "నేను 45 సంవత్సరాలు, వరంగల్‌లో రైతను, 2 ఎకరాలు భూమి ఉంది",
        "నేను 28 సంవత్సరాలు, హైదరాబాద్‌లో ఉన్నాను, అవివాహితురాలను",
        "నేను 60 సంవత్సరాలు, నిజాంబాద్‌లో ఉన్నాను, వితంతువు",
    ]
else:
    st.markdown("### 🎤 Find your schemes")
    st.markdown("Speak to us, or type below.")
    utter_label = "Tell us about yourself"
    btn_label = "Find my schemes"
    samples = [
        "I am 45, a farmer in Warangal with 2 acres of land",
        "I am 28 years old, female, from Hyderabad, unmarried",
        "I am 60 and I live in Nizamabad, I am a widow",
    ]

text = st.text_area(utter_label, key="utterance_input", height=110,
                    placeholder=samples[0])

cols = st.columns([1, 1, 1, 1])
audio_clip = None
with cols[0]:
    if st.button("🎙️ Load sample", use_container_width=True):
        st.session_state["utterance_input"] = samples[0]
        st.rerun()
with cols[1]:
    if st.button("🎤 Speak instead", use_container_width=True):
        st.info("Microphone capture uses the browser. Use the public website for one-tap "
                "voice input, or upload an audio clip below.")
with cols[2]:
    if st.button(btn_label, type="primary", use_container_width=True):
        utter = (st.session_state.get("utterance_input") or "").strip()
        if utter:
            data, meta = llm.extract_profile(utter)
            p = Profile(
                age=data.get("age"), gender=data.get("gender"), state=data.get("state"),
                caste=data.get("caste_category"), occupation=data.get("occupation"),
                land_acres=data.get("land_acres"), annual_income=data.get("annual_income"),
                disability=data.get("disability"), widowed=data.get("widowed"),
                family_type=data.get("family_type"),
                language=data.get("language", "en"), raw_utterance=utter,
            )
            st.session_state[STATE_KEY]["profile"] = p
            run_match(p)
with cols[3]:
    up = st.file_uploader("Audio clip", type=["wav", "mp3", "webm", "ogg", "m4a"],
                          label_visibility="collapsed")
    if up is not None:
        audio_clip = up.getvalue()

if audio_clip:
    with st.spinner("Transcribing..."):
        result = speech.transcribe(audio_clip)
    if result.get("text"):
        st.success(result["text"])
        data, meta = llm.extract_profile(result["text"])
        p = Profile(
            age=data.get("age"), gender=data.get("gender"), state=data.get("state"),
            caste=data.get("caste_category"), occupation=data.get("occupation"),
            land_acres=data.get("land_acres"), annual_income=data.get("annual_income"),
            family_type=data.get("family_type"), language=data.get("language", "en"),
            raw_utterance=result["text"],
        )
        st.session_state[STATE_KEY]["profile"] = p
        run_match(p)
    elif result.get("error"):
        st.error(result["error"])

p = st.session_state[STATE_KEY]["profile"]
if p:
    st.divider()
    st.subheader("What we understood" if st.session_state[STATE_KEY]["lang"] == "en"
                 else "మేము అర్థం చేసుకున్నది")
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Age", p.age if p.age else "—")
    c2.metric("Gender", (p.gender or "—").title())
    c3.metric("State", p.state or "—")
    c4.metric("Caste", (p.caste or "—").upper())
    c5.metric("Occupation", (p.occupation or "—").title())

    decisions = st.session_state[STATE_KEY]["decisions"]
    matches = [d for d in decisions if d.status == MATCH]
    unknown = [d for d in decisions if d.status == "unknown"]

    st.subheader(f"Schemes you may qualify for ({len(matches)})"
                 if st.session_state[STATE_KEY]["lang"] == "en"
                 else f"మీకు అర్హత ఉన్న పథకాలు ({len(matches)})")

    if not matches:
        st.info("We could not confirm any scheme yet. Add more details below.")
    for d in matches:
        with st.expander(f"{d.short_title or d.scheme_id} — {d.name_en}"):
            st.write(d.benefit_summary_en)
            if d.benefit_summary_te:
                st.caption(d.benefit_summary_te)
            if d.reasons:
                st.markdown("**Why this matches**")
                for r in d.reasons:
                    st.markdown(f"- {r}")
            if d.documents_en:
                st.markdown("**Documents required**")
                for doc in d.documents_en:
                    st.markdown(f"- {doc}")
            if d.application_steps_en:
                st.markdown("**How to apply**")
                for i, step in enumerate(d.application_steps_en[:6], 1):
                    st.markdown(f"{i}. {step}")
            st.markdown(f"[Official page]({d.source_url})")

    with st.expander(f"Schemes we could not decide yet ({len(unknown)})"):
        for d in unknown:
            st.markdown(f"- **{d.short_title or d.scheme_id}** — {d.name_en}")

    st.divider()
    st.caption("This is a learning project, not a government service. "
               "Always confirm on the official portal before applying.")
