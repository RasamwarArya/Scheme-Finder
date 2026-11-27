"""Chapters 3-8, references and appendices of the final report."""
from __future__ import annotations

import json
from pathlib import Path

from report_base import (BODY, CAPTION, GREEN, GREEN2, H1, H2, H3, NOTE, P, B,
                         ROOT, SHOTS, FIGS, table, te, figure)
from reportlab.lib.units import mm
from report_ch1_2 import CORPUS, STATS, scheme_table


# ------------------------------------------------------------------ ch 3
def chapter3():
    out = [P("CHAPTER 3 &nbsp;&mdash;&nbsp; EXISTING AND PROPOSED SYSTEMS", H1)]
    out.append(P("3.1 Introduction", BODY))
    out.append(P(
        "This chapter examines the systems a rural user currently encounters, identifies why each "
        "falls short, presents the proposed system, and compares the two.", BODY))

    out.append(P("3.2 Existing System Study", H2))
    out.append(P("<b>3.2.1 The myScheme portal</b>", H3))
    out.append(P(
        f"The national portal indexes {STATS['index_total']:,} central and state schemes and is "
        "the authoritative aggregator. It provides eligibility conditions, benefits, required "
        "documents and application procedures for each scheme, and publishes the content in a "
        "number of Indian languages. Its data is the single source from which this project draws "
        "every scheme fact.<br/><br/>"
        "As an interface it assumes a user who can read, can articulate a search term, and can "
        "persist through a form designed in government English. Nothing in it is designed around "
        "the act of discovering that a relevant scheme exists.", BODY))
    out.append(P("<b>3.2.2 State welfare portals and welfare boards</b>", H3))
    out.append(P(
        "Telangana publishes its welfare schemes through individual programme portals and through "
        "the welfare boards that administer them — for example the construction workers' board for "
        "maternity benefit, marriage gift and disability relief, and the agricultural "
        "departments for crop insurance and farm-input support. These pages carry accurate and "
        "often detailed information, but they are fragmented by department, and a user must "
        "already know which department administers the benefit they need.", BODY))
    out.append(P("<b>3.2.3 Common service centres and form-filling assistants</b>", H3))
    out.append(P(
        "Common service centres and assisted form-filling tools address a real problem — the "
        "application forms themselves are long — but they operate at the point of application. "
        "They help a user complete a form for a scheme already in hand. They do not help the user "
        "find the scheme, and they require a physical visit.", BODY))
    out.append(P("<b>3.2.4 General-purpose AI assistants</b>", H3))
    out.append(P(
        "Conversational assistants can answer questions about schemes in a user's language, and "
        "recent work has produced several such systems. Their limitation for this use case is "
        "that they typically decide eligibility by language-model reasoning over retrieved text. "
        "Chapter 7 quantifies what that costs.", BODY))

    out.append(P("3.3 Limitations of the Existing Systems", H2))
    rows = [
        ["System", "Limitation", "Effect on the rural user"],
        ["myScheme portal", "Text search; no conversational entry point; eligibility must be "
                            "read and interpreted by the user",
         "A user who does not know a scheme exists never searches for it"],
        ["State portals", "Fragmented by department and by programme",
         "The user must already know the administering body"],
        ["Form-filling assistants", "Assist with filing, not with discovering; centre visit "
                                    "required",
         "No help at the stage where the scheme is still unknown"],
        ["AI chatbots", "Eligibility decided by model reasoning; no verifiable rule trail",
         "A confident but incorrect answer can send a user on a fruitless journey"],
    ]
    out.append(table(rows, [32 * 2.835, 60 * 2.835, 58 * 2.835], fs=8))
    out.append(P("<b>Table 3.1:</b> Limitations of the existing systems.", CAPTION))

    out.append(P("3.4 Proposed System — Scheme Finder", H2))
    out.append(P(
        "Scheme Finder is a voice-first assistant that converts a spoken description of a "
        "person's circumstances into a verified list of the government schemes they qualify for. "
        "It has four layers, described fully in Chapter 5.", BODY))
    out.append(B("<b>Input layer.</b> Speech, typed text, or pasted text, in Telugu or English. "
                 "Speech recognition runs locally; the static website uses the browser's own "
                 "speech recognition."))
    out.append(B("<b>Understanding layer.</b> A language model converts the free-form utterance "
                 "into a fixed schema — age, gender, state, caste category, occupation, land "
                 "holding, income. A conservative rule-based fallback is used when no model "
                 "endpoint is configured."))
    out.append(B("<b>Decision layer.</b> A deterministic rule engine evaluates the profile against "
                 "the eligibility rules published in the government index. It returns a match, an "
                 "ineligible result with the reason, or an unknown result when there is not yet "
                 "enough information. No language model and no network call participates."))
    out.append(B("<b>Delivery layer.</b> Results are shown in the user's language with the reason "
                 "for each decision, the benefit, the required documents, the application steps "
                 "and a link to the official government page. The answer can also be spoken "
                 "aloud."))
    out.append(P(
        "Two properties follow directly from this structure and are the reason for the project's "
        "credibility. First, every decision is traceable to a rule the government wrote. "
        "Second, the decision path has no external dependency, so the system still gives correct "
        "answers when the network or the model endpoint is unavailable.", BODY))

    out.append(P("3.5 Comparison Between Existing and Proposed Systems", H2))
    rows = [
        ["Feature", "Existing portal", "AI assistants", "Scheme Finder"],
        ["Primary input", "Text search", "Text / voice", "Voice or text, Telugu / English"],
        ["How eligibility is decided", "User reads the rules",
         "Model reasoning over text", "Government structured rules, evaluated by the system"],
        ["Requires the user to already know the scheme", "Yes", "No", "No"],
        ["Language of the response", "Official translation", "User's language", "User's language"],
        ["Reason shown for each result", "Only for the scheme already open", "Model reasoning",
         "The exact rule that fired"],
        ["Works without internet", "No", "No", "Yes — decision path is local"],
        ["Can invent a scheme or an amount", "No", "Yes, possible", "No — facts come from the corpus"],
        ["States “you do not qualify” when information is missing", "No", "Possible",
         "No — reports “unknown” instead"],
    ]
    out.append(table(rows, [42 * 2.835, 38 * 2.835, 34 * 2.835, 46 * 2.835], fs=7.8))
    out.append(P("<b>Table 3.2:</b> Comparison between the existing systems and the proposed "
                 "system.", CAPTION))

    out.append(P("3.6 Chapter Summary", BODY))
    out.append(P(
        "Existing systems are authoritative but not accessible; AI assistants are accessible but "
        "not verifiable. The proposed system takes the authority from the government data and "
        "the accessibility from the voice interface, and keeps the two apart so that neither "
        "compromises the other.", BODY))
    return out


# ------------------------------------------------------------------ ch 4
def chapter4():
    out = [P("CHAPTER 4 &nbsp;&mdash;&nbsp; SYSTEM REQUIREMENTS AND TECHNOLOGIES", H1)]
    out.append(P("4.1 Introduction", BODY))
    out.append(P(
        "This chapter states the hardware and software environment, and explains the role each "
        "technology plays in the system and why it was chosen over the alternatives.", BODY))

    out.append(P("4.2 Hardware Requirements", H2))
    rows = [["Component", "Specification", "Purpose"],
            ["Processor", "x86-64, 4 cores or more", "CPU inference for Whisper and the model calls"],
            ["Memory", "8 GB minimum, 16 GB recommended", "Model weights, corpus, and the web stack"],
            ["Disk", "5 GB free", "Model checkpoints (Whisper small, ONNX runtime) and the corpus"],
            ["Display", "Any", "The web interface is responsive from 390 px upwards"],
            ["Microphone", "Any input device", "Voice input through the browser"],
            ["Network", "Optional", "Required only for the model endpoint and text-to-speech; "
                                    "the decision path works offline"]]
    out.append(table(rows, [32 * 2.835, 58 * 2.835, 60 * 2.835], fs=8))
    out.append(P("<b>Table 4.1:</b> Hardware requirements.", CAPTION))

    out.append(P("4.3 Software Requirements", H2))
    rows = [["Software / tool", "Version", "Purpose"],
            ["Windows", "10 / 11", "Development and demonstration environment"],
            ["Python", "3.14", "All server-side and client-side modules"],
            ["FastAPI", "≥ 0.110", "REST API and static-site delivery"],
            ["Uvicorn", "≥ 0.27", "ASGI server"],
            ["Streamlit", "≥ 1.30", "Demonstration interface"],
            ["faster-whisper", "≥ 1.0", "Offline speech-to-text (Whisper small, int8)"],
            ["gTTS", "≥ 2.5", "Text-to-speech output in Telugu and English"],
            ["NVIDIA NIM", "Free tier", "Profile extraction and explanation, via the OpenAI-compatible endpoint"],
            ["requests / urllib", "stdlib", "HTTP client for the model endpoint and the scheme API"],
            ["pypdfium2, pdfplumber, Pillow", "≥ 4.20 / 0.11 / 10.0", "Document handling"],
            ["Node.js", "≥ 18", "Syntax checking of the website's JavaScript"],
            ["Git", "≥ 2.40", "Version control"],
            ["GitHub Actions", "—", "Automated deployment of the website to GitHub Pages"],
            ["Cloudflared", "Latest", "Public demonstration URL over a quick tunnel"]]
    out.append(table(rows, [46 * 2.835, 26 * 2.835, 78 * 2.835], fs=8))
    out.append(P("<b>Table 4.2:</b> Software requirements and their role.", CAPTION))

    out.append(P("4.4 Technologies Used", H2))
    out.append(P("<b>4.4.1 myScheme public API (API Setu)</b>", H3))
    out.append(P(
        "The scheme corpus is built from the myScheme first-party API Setu proxy on the official "
        "government domain. Three endpoints are used: a scheme detail endpoint returning the "
        "complete document in a requested language, a documents endpoint, and a search-facets "
        "endpoint that exposes the structured index. No key or login is required, and the "
        "public robots policy permits the paths used.<br/><br/>"
        "Two behaviours of this endpoint were found during implementation and are documented in "
        "the project notes: the offset parameter is <i>from</i> rather than <i>page</i>, and only "
        "the <i>beneficiaryState</i> and <i>level</i> filters and the separate <i>keyword</i> "
        "parameter are honoured — filters on <i>slug</i> or <i>schemeName</i> are silently "
        "ignored. The corpus builder works around both.", BODY))
    out.append(P("<b>4.4.2 NVIDIA NIM</b>", H3))
    out.append(P(
        "The model endpoint is served from NVIDIA's NIM platform through an OpenAI-compatible "
        "chat-completions interface. The key used in this project is from the free personal tier, "
        "so the system incurs no cost — a deliberate choice given that this is a student project "
        "and that the scheme data itself is entirely free.<br/><br/>"
        "Two model tiers are used. A small non-reasoning model performs profile extraction, "
        "returning a fixed JSON schema in about one second. A larger reasoning model performs "
        "the explanation re-wording, where quality matters more than latency and the user is "
        "reading rather than waiting. A practical detail found during implementation: the "
        "reasoning models consume several hundred tokens on reasoning before producing an answer, "
        "so the token budget must be set generously or the response body is returned empty.", BODY))
    out.append(P("<b>4.4.3 faster-whisper</b>", H3))
    out.append(P(
        "Speech recognition uses the faster-whisper implementation of Whisper with the small "
        "checkpoint, int8 quantised, on the CPU. It runs entirely locally, needs no key and no "
        "network at inference time, and handles Telugu and code-switched Telugu–English speech. "
        "The small checkpoint was selected after measuring that the larger one did not improve "
        "the end-to-end interaction enough to justify its latency on this hardware.", BODY))
    out.append(P("<b>4.4.4 gTTS</b>", H3))
    out.append(P(
        "Text-to-speech uses gTTS, which requires a network connection but no credentials, and "
        "produces natural-enough Telugu and English audio for a spoken answer. The browser's own "
        "speech synthesis is used as a fallback on the static site.", BODY))
    out.append(P("<b>4.4.5 FastAPI and Uvicorn</b>", H3))
    out.append(P(
        "FastAPI provides the REST interface and serves the public website. It was chosen over a "
        "purely static deployment because the website needs the model endpoint for profile "
        "extraction, and because serving both the site and the API from one process keeps the "
        "demonstration to a single command. CORS is enabled so that the static build can also be "
        "hosted independently.", BODY))
    out.append(P("<b>4.4.6 Streamlit</b>", H3))
    out.append(P(
        "Streamlit provides a second, demonstration-oriented interface used for the viva. It "
        "reads the same corpus and calls the same rule engine, so the two interfaces cannot "
        "disagree about an eligibility result.", BODY))
    out.append(P("<b>4.4.7 The rule engine</b>", H3))
    out.append(P(
        "The rule engine is plain Python with no third-party dependency. It reads the structured "
        "eligibility fields from the corpus and evaluates four checks — state, age, family type "
        "and demographic restriction — returning a three-valued verdict with a reason for each. "
        "It contains no model client and no network code at all, and a test asserts this.", BODY))

    out.append(P("4.5 Development Environment", BODY))
    out.append(P(
        "The project was developed on a Windows 11 workstation with a 4-core processor and 16 GB "
        "of memory, using Python 3.14 for all modules and Node.js for checking the website's "
        "JavaScript syntax. The corpus builder, the rule engine tests, the figure generator and "
        "the report generator all run on the same interpreter with no containerisation, which "
        "keeps the reproduction instructions short for a panel to follow.", BODY))
    return out


# ------------------------------------------------------------------ ch 5
def chapter5():
    out = [P("CHAPTER 5 &nbsp;&mdash;&nbsp; SYSTEM ARCHITECTURE AND DESIGN", H1)]
    out.append(P("5.1 Introduction", BODY))
    out.append(P(
        "This chapter describes the architecture, the data schema, the rule engine and the "
        "end-to-end algorithm.", BODY))

    out.append(P("5.2 Design Goals and Constraints", H2))
    out.append(B("<b>G1 — No scheme fact may be generated.</b> Every amount, document list and "
                 "eligibility condition must be traceable to the government source."))
    out.append(B("<b>G2 — Every decision must be explainable.</b> The user must be shown the rule "
                 "that produced the verdict, in their language."))
    out.append(B("<b>G3 — Missing information is not a negative answer.</b> “Unknown” must be "
                 "distinguishable from “not eligible”."))
    out.append(B("<b>G4 — The decision path must not depend on the network.</b> A user in a poor "
                 "connectivity area must still receive a correct list."))
    out.append(B("<b>G5 — One rule set, many front ends.</b> The website, the API and the "
                 "Streamlit demo must produce identical answers."))
    out.append(B("<b>G6 — Nothing is invented, and the source is always one click away.</b> Each "
                 "result links to the official government page."))

    out.append(P("5.3 System Architecture", H2))
    out.append(P(
        "The architecture separates the system into four layers by responsibility, with the "
        "boundary between the second and third layers carrying the project's central "
        "guarantee.", BODY))
    out += figure(FIGS / "fig-architecture.png", width=168 * mm,
                  caption="Logical architecture of the Scheme Finder. The language model "
                          "appears only in the understanding layer and in the explanation "
                          "step; the rule engine in the decision layer has no model or network "
                          "dependency.", num="5.1")

    out.append(P("5.4 Module Description", H2))
    rows = [["Module", "Responsibility", "Model / network dependency"],
            ["core/corpus.py", "Loads and indexes the verified corpus; normalises demographics",
             "None — local file only"],
            ["core/eligibility.py", "Evaluates the four checks and produces the three-valued "
                                    "verdict with reasons", "None — local computation only"],
            ["core/llm.py", "Profile extraction from free text; re-wording of verified facts",
             "NVIDIA NIM endpoint"],
            ["core/speech.py", "Offline speech-to-text; text-to-speech",
             "None for STT; network for gTTS"],
            ["api/main.py", "REST endpoints; serves the website", "Delegates to the modules above"],
            ["ui/app.py", "Streamlit demonstration interface", "Delegates to the modules above"],
            ["web/app.js", "Browser-side mirror of the rule engine for the static build",
             "None for matching; API when available"],
            ["scripts/fetch_schemes.py", "Rebuilds the corpus from the live government API",
             "Government API"],
            ["scripts/build_web_snapshot.py", "Derives the static-site snapshot from the corpus",
             "None"]]
    out.append(table(rows, [36 * 2.835, 66 * 2.835, 48 * 2.835], fs=7.8))
    out.append(P("<b>Table 5.1:</b> Module responsibilities and their dependencies.", CAPTION))

    out.append(P("5.5 Scheme Corpus and Data Schema", H2))
    out.append(P(
        "Each scheme is stored as a record of forty-three fields. The identity fields carry the "
        "slug, the official names in both languages, the short title, the level, the nodal "
        "ministry and department, the government categories and the scheme-for value. The "
        "verified-text fields carry the brief, objective, benefits, eligibility, exclusions, "
        "definitions, required documents and application steps in English and Telugu, each one "
        "taken verbatim from the source. The rules field carries the structured eligibility: the "
        "beneficiary states, the scheme-for value and the age bounds for each demographic group, "
        "each expressed as a lower and upper bound.<br/><br/>"
        "Every record additionally carries the public myScheme URL it was read from, the date it "
        "was retrieved, the data source, and boolean completeness flags. A record whose "
        "<i>complete</i> flag is false is not fit to be shown to a user, and the completeness "
        "flags are asserted by the test suite.", BODY))
    rows = [["Field group", "Example", "Provenance"],
            ["Identity", "<i>name_en, name_te, short_title, level, ministry</i>",
             "Scheme detail endpoint"],
            ["Verified text", "<i>benefits_en, benefits_te, eligibility_en, eligibility_te, "
                              "documents_en, documents_te, application_steps_en</i>",
             "Scheme detail and documents endpoints, verbatim"],
            ["Structured rules", "<i>age_bounds: {female: {gte, lte}, sc: {gte, lte}, …}</i>, "
                                 "<i>beneficiary_states, scheme_for</i>",
             "Search-facets index"],
            ["Provenance", "<i>source_url, verified_on, data_source</i>", "Added by the builder"],
            ["Completeness", "<i>has_benefits, has_eligibility, has_documents, has_telugu, "
                             "has_rules, complete</i>", "Computed by the builder"]]
    out.append(table(rows, [30 * 2.835, 82 * 2.835, 38 * 2.835], fs=7.8))
    out.append(P("<b>Table 5.2:</b> Corpus record structure.", CAPTION))

    out.append(P("5.6 The Eligibility Rule Engine", H2))
    out.append(P(
        "The engine evaluates four checks and combines them into a three-valued verdict. The "
        "checks are deliberately narrow: each one corresponds to a field the government itself "
        "publishes in structured form.", BODY))
    out.append(B("<b>State.</b> If the scheme lists specific beneficiary states and the applicant "
                 "is in a different one, the scheme is ineligible and the reason names the "
                 "eligible state. Central schemes, listed for all states, always pass."))
    out.append(B("<b>Age.</b> The engine selects the age bands that apply to the applicant — "
                 "their caste category, their gender, and where relevant their widowhood or "
                 "disability status — and checks the age against those bands. A band that the "
                 "source does not publish for the applicant is not applied."))
    out.append(B("<b>Family type.</b> A scheme published for a family is not offered to an "
                 "applicant who stated they are an individual. This check fires only when the "
                 "applicant actually said so; an inferred value never excludes a scheme."))
    out.append(B("<b>Demographic restriction.</b> Some schemes are published with no general band "
                 "at all — PM Ujjwala 2.0 lists only a female band, and Dalit Bandhu only a "
                 "scheduled-caste band. Such a scheme is restricted to those groups, and an "
                 "applicant outside them is ineligible rather than merely unknown. A small number "
                 "of schemes instead carry an explicit gender requirement in their eligibility "
                 "text (“should be a woman”, “(Women only)”, “unmarried girl”); the engine "
                 "recognises these unambiguous markers and applies them, quoting the official "
                 "wording in the reason."))
    out.append(P(
        "The combination rule is what makes the three-valued verdict meaningful. If any check "
        "fails, the verdict is <i>ineligible</i> and the failing rule is stated. If no check "
        "fails and at least one check could be evaluated, the verdict is <i>match</i>. If no check "
        "could be evaluated — the applicant has said too little — the verdict is <i>unknown</i>. "
        "The engine never returns “not eligible” for want of information.", BODY))
    rows = [["Condition", "Verdict", "Reason shown"],
            ["A check fails", "ineligible", "The rule that failed, with the bound or state named"],
            ["All evaluable checks pass", "match", "The checks that passed, with their bounds"],
            ["No check could be evaluated", "unknown", "A prompt to supply more information"],
            ["Applicant contradicts a rule", "ineligible", "The rule, quoted from the source"]]
    out.append(table(rows, [44 * 2.835, 28 * 2.835, 78 * 2.835], fs=8))
    out.append(P("<b>Table 5.3:</b> Three-valued decision logic.", CAPTION))

    out.append(P("5.7 Proposed Methodology", H2))
    out.append(P(
        "The complete flow from a spoken sentence to a spoken answer is shown in Figure 5.2. "
        "Note the two points at which the model participates and the single point at which it "
        "does not.", BODY))
    out += figure(FIGS / "fig-flow.png", width=160 * mm,
                  caption="End-to-end flow of the proposed methodology. The rule engine is the "
                          "only component that decides eligibility; every fact it uses is "
                          "read from the government corpus.", num="5.2")

    out.append(P("5.8 Chapter Summary", BODY))
    out.append(P(
        "The architecture places a hard boundary between understanding and deciding. Everything "
        "needed for a correct eligibility answer is local, structured and testable; everything "
        "the model contributes is either interpretation or presentation. Chapter 6 presents the "
        "implementation of these modules and Chapter 7 the evidence that they behave as "
        "described.", BODY))
    return out
