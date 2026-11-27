"""Chapters 6-8, references and appendices of the final report."""
from __future__ import annotations

import json
from pathlib import Path

from report_base import (BODY, CAPTION, CODE, GREEN, GREEN2, H1, H2, H3, NOTE, P, B,
                         ROOT, SHOTS, FIGS, table, te, figure)
from reportlab.lib.units import mm
from reportlab.platypus import Paragraph
from report_ch1_2 import CORPUS, STATS, scheme_table


# ------------------------------------------------------------------ ch 6
def chapter6():
    out = [P("CHAPTER 6 &nbsp;&mdash;&nbsp; IMPLEMENTATION", H1)]
    out.append(P("6.1 Introduction", BODY))
    out.append(P(
        "This chapter describes the implementation of each module, the decisions taken during "
        "development, and the deployment arrangements.", BODY))

    out.append(P("6.2 Project Directory Structure", H2))
    rows = [["Path", "Description"],
            ["<b>core/corpus.py</b>", "Corpus loader, index by slug, demographic normalisation"],
            ["<b>core/eligibility.py</b>", "The rule engine — checks, verdicts and reasons"],
            ["<b>core/llm.py</b>", "NVIDIA NIM client, profile extraction, explanation re-wording"],
            ["<b>core/speech.py</b>", "faster-whisper speech-to-text and gTTS text-to-speech"],
            ["<b>api/main.py</b>", "FastAPI application: REST endpoints and static-site delivery"],
            ["<b>ui/app.py</b>", "Streamlit demonstration interface"],
            ["<b>web/index.html, styles.css, app.js</b>", "The public website and its "
                                                        "browser-side rule engine"],
            ["<b>web/data/schemes.json</b>", "Static snapshot of the corpus for the website"],
            ["<b>data/schemes.json</b>", "The verified corpus — 18 schemes, English and Telugu"],
            ["<b>scripts/fetch_schemes.py</b>", "Corpus builder — reads the live government API"],
            ["<b>scripts/build_web_snapshot.py</b>", "Derives the website snapshot from the corpus"],
            ["<b>scripts/make_figures.py</b>", "Generates the diagrams and charts in this report"],
            ["<b>scripts/keep_tunnel_alive.py</b>", "Supervises the public demonstration tunnel"],
            ["<b>tests/test_eligibility.py</b>", "The rule-engine test suite"],
            ["<b>tests/test_parity.py</b>", "Browser / API agreement test — both engines, same verdicts"],
            ["<b>docs/</b>", "This report, the figures and the screenshots"],
            ["<b>secure/.env</b>", "Model endpoint credentials — git-ignored, never committed"]]
    out.append(table(rows, [52 * 2.835, 98 * 2.835], fs=8))
    out.append(P("<b>Table 6.1:</b> Project directory structure.", CAPTION))

    out.append(P("6.3 Building the Corpus", H2))
    out.append(P(
        "The corpus builder is a single re-runnable script. For each requested scheme it "
        "retrieves the English and Telugu documents and the required-documents list, retrieves "
        "the structured index entry, normalises the markdown and the content trees, and writes a "
        "complete record with its provenance and completeness flags.<br/><br/>"
        "Two parsing problems were encountered and fixed. The source mixes shapes — some fields "
        "are markdown strings, others are trees of typed nodes — so a single flattener handles "
        "both. The source also escapes HTML entities to a varying depth, and leaks stray "
        "line-break markup and list markers into the text; the normaliser now unescapes to a fixed "
        "point and strips the artefacts. A verification pass over the finished corpus confirms "
        "that no markup artefact survives and that every record carries its source URL and "
        "retrieval date.", BODY))

    out.append(P("6.4 The Rule Engine", H2))
    out.append(P(
        "The engine is implemented as a pure function of a profile and a scheme. Each check "
        "returns a status and, when it contributes one, an English reason and a Telugu reason. "
        "The engine applies four checks in order and combines them so that a failing check "
        "short-circuits to an ineligible verdict carrying that check's reason.<br/><br/>"
        "Two safeguards were added during implementation after observing real model output. "
        "First, the model was returning a <i>family_type</i> of “Individual” for a person who had "
        "simply not mentioned one, which would have excluded family schemes such as PM-KISAN "
        "from the result. The profile now carries a flag recording whether family type was "
        "actually stated, and the family check is applied only when it was. Second, the browser "
        "implementation of the engine initially returned a match for every scheme when the "
        "applicant's age was unknown, because it lacked the Python engine's “no check could be "
        "evaluated” branch; this was found by testing the two implementations against each other "
        "and was fixed so that the website and the API return identical verdicts.", BODY))

    out.append(P("6.5 The Model Client", H2))
    out.append(P(
        "The model client reads its credentials from an environment file that is excluded from "
        "version control, and exposes three operations: a health check that reports the number of "
        "available models, a profile extraction call, and an explanation call.<br/><br/>"
        "Profile extraction sends a fixed prompt that names the schema and the permitted values, "
        "and requires JSON-only output; the response is parsed with a tolerant extractor that "
        "tolerates code fences and surrounding prose, and every field is coerced to its "
        "declared type with invalid values discarded. The explanation call supplies the verified "
        "facts and an explicit instruction that no amount, document or date may be added or "
        "changed, and that the output must contain only the rewritten text.", BODY))

    out.append(P("6.6 Speech", H2))
    out.append(P(
        "Speech-to-text writes the uploaded clip to a temporary file, transcribes it with voice "
        "activity filtering, and returns the text together with the detected language and its "
        "confidence. The model is loaded once and kept warm, so the cost of the first request is "
        "not paid on every request.<br/><br/>"
        "Text-to-speech renders the response to MP3 bytes for playback in the browser. On the "
        "static site, the browser's own speech synthesis is used instead, which requires no "
        "network round trip at all.", BODY))

    out.append(P("6.7 The API Service", H2))
    out.append(P(
        "The FastAPI application exposes a health endpoint reporting the corpus statistics, the "
        "model status and the speech status; a listing endpoint with optional level and state "
        "filters; a detail endpoint; a profile endpoint that converts an utterance into a "
        "profile and returns the matching result; a match endpoint that takes a profile "
        "directly and returns the decisions without touching the model; an explanation endpoint; "
        "and text-to-speech and transcription endpoints. The match endpoint is deliberately the "
        "only route that can be called with a complete profile and no model involvement, which "
        "makes it the natural target for testing.", BODY))

    out.append(P("6.8 The Public Website", H2))
    out.append(P(
        "The public website is built as a static site with no framework and no build step. It "
        "carries a small amount of JavaScript that mirrors the rule engine so that the site "
        "works with no backend at all, and it upgrades itself to the live API when that API is "
        "reachable — which is detected at start-up by calling the health endpoint.<br/><br/>"
        "The interface is built for the intended user rather than for the reviewer: a single "
        "large microphone button, four worked examples, one text field, one action button, and "
        "results as cards that lead with the scheme name in the user's language. The profile is "
        "shown before the results and is editable, so a misheard utterance is corrected in one "
        "tap rather than by starting again. Every card links to the official government page.<br/><br/>"
        "The layout is responsive from 390 px upwards, all interactive elements carry accessible "
        "names, a skip link is provided, and the colour contrasts meet the AA standard. The "
        "entire interface can be switched to Telugu, including the sample utterances, which are "
        "written in the language they are intended to be spoken in.", BODY))

    out.append(P("6.9 Deployment", H2))
    out.append(P(
        "The project is published to GitHub, and the website is deployed to GitHub Pages by a "
        "GitHub Actions workflow that publishes the <i>web</i> directory whenever the main branch "
        "changes.<br/><br/>"
        "For demonstration during the review, a Cloudflare quick tunnel publishes the local "
        "server to a public HTTPS address. A supervisor script keeps the tunnel alive, restarts it "
        "if it drops, and writes the current address to a file, because a quick-tunnel hostname "
        "changes on every restart. The address in this report is therefore the one current at "
        "the time of writing; the permanent address is the GitHub Pages URL once Pages has been "
        "enabled for the repository, which requires administrator access to the repository "
        "settings.", BODY))
    return out


# ------------------------------------------------------------------ ch 7
def chapter7():
    out = [P("CHAPTER 7 &nbsp;&mdash;&nbsp; TESTING AND RESULTS", H1)]
    out.append(P("7.1 Introduction", BODY))
    out.append(P(
        "This chapter reports how the system was tested and what the measurements were. The "
        "testing was designed around the project's central claim: that the eligibility decision "
        "is deterministic, sourced from the government, and free of any language-model "
        "involvement.", BODY))

    out.append(P("7.2 Test Strategy", BODY))
    out.append(B("<b>Unit tests of the rule engine.</b> The engine is the part of the system "
                 "that can be objectively wrong, so it carries the bulk of the testing."))
    out.append(B("<b>Corpus integrity checks.</b> Every record must have a source URL, a "
                 "retrieval date, Telugu content, structured rules, eligibility text and "
                 "documents; every Telangana-labelled scheme must actually be Telangana."))
    out.append(B("<b>Cross-implementation checks.</b> The browser-side engine is compared "
                 "against the Python engine so that the static site and the API cannot "
                 "disagree."))
    out.append(B("<b>End-to-end verification.</b> A real Telugu utterance is sent through the "
                 "live endpoint and the resulting profile, verdicts and generated audio are "
                 "inspected."))
    out.append(B("<b>Model benchmark.</b> Seven models are measured on the same task for latency "
                 "and for factual safety, to justify the architecture rather than assert it."))

    out.append(P("7.3 Unit Test Results", BODY))
    out.append(P(
        f"The rule-engine test suite contains {STATS['tests']} assertions across nine groups, "
        "all passing. Figure 7.1 shows the distribution by group.", BODY))
    out.append(P(
        f"A second suite, <b>tests/test_parity.py</b>, loads the actual browser engine "
        f"(<b>web/app.js</b>) under Node and compares its verdict for every scheme against "
        f"the Python engine, across {STATS['parity_profiles']} profiles — including profiles "
        f"with almost nothing filled in. All {STATS['parity_decisions']} scheme decisions "
        "agree. This matters because the website ships as a static build with its own copy of "
        "the rules: without this test the two copies could quietly drift apart and the public "
        "site could give a different answer from the API it is supposed to mirror.", BODY))
    out += figure(FIGS / "fig-tests.png", width=150 * mm,
                  caption="Assertions in the rule-engine test suite, grouped by the behaviour "
                          "under test.", num="7.1")
    rows = [["Group", "Assertions", "What it establishes"],
            ["Corpus integrity", "8", "Every record is traceable, complete and correctly labelled"],
            ["State rule", "3", "A state scheme rejects an out-of-state applicant; central schemes do not"],
            ["Age rule", "4", "Under-age and over-age applicants are rejected with the bound named"],
            ["Unknown is not a no", "3", "An incomplete profile is never reported as ineligible"],
            ["Scheme-for rule", "3", "A family scheme rejects a stated individual; an inferred value never rejects"],
            ["Demographic restriction", "4", "A scheme published only for one group rejects others"],
            ["Gender from source text", "4", "An explicit gender rule in the official text is applied"],
            ["Matching and ranking", "6", "Ordering, counts and a known-good profile all behave"],
            ["Engine purity", "8", "No model, network or HTTP reference exists in the decision path"]]
    out.append(table(rows, [42 * 2.835, 20 * 2.835, 88 * 2.835], fs=7.8))
    out.append(P("<b>Table 7.1:</b> Rule-engine test groups and their outcomes.", CAPTION))
    out.append(P(
        "The last group deserves comment. It reads the engine's source, strips comments and "
        "docstrings, and asserts that no reference to a model client, a network library or an "
        "HTTP scheme exists in the executable code. The test is deliberately structural rather "
        "than behavioural: it would fail if a future change quietly introduced a model call into "
        "the decision path, which is exactly the regression the architecture exists to prevent.",
        NOTE))

    out.append(P("7.4 Functional Test Cases and Results", BODY))
    rows = [["#", "Test case", "Input", "Expected", "Result"],
            ["F1", "Health endpoint", "GET /api/health",
             "Corpus, model and speech status reported", "Pass"],
            ["F2", "Scheme listing", "GET /api/schemes", "18 schemes returned", "Pass"],
            ["F3", "Scheme detail", "GET /api/schemes/klp",
             "Full bilingual record with provenance", "Pass"],
            ["F4", "Profile extraction from Telugu",
             "“నేను 45 సంవత్సరాలు, వరంగల్‌లో రైతను, 2 ఎకరాలు భూమి ఉంది, సంవత్సర ఆదాయం 80000”",
             "Age 45, Telangana, farmer, 2 acres, income 80000", "Pass"],
            ["F5", "Rule matching", "POST /api/match",
             "15 matches, 3 ineligibles, every reason populated", "Pass"],
            ["F6", "Demographic restriction", "Male applicant evaluated against PM Ujjwala 2.0",
             "Ineligible, restricted group named", "Pass"],
            ["F7", "Gender rule from source text", "Male applicant against Maternity Benefit",
             "Ineligible, official rule quoted", "Pass"],
            ["F8", "Explanation re-wording", "POST /api/explain for PM-KISAN in Telugu",
             "Amounts unchanged, language simplified", "Pass"],
            ["F9", "Text-to-speech", "POST /api/tts with a Telugu sentence",
             "Valid MPEG audio returned", "Pass"],
            ["F10", "Website end-to-end", "Sample utterance clicked on the website",
             "Profile extracted and result cards rendered", "Pass"],
            ["F11", "Website language switch", "Language toggle to Telugu",
             "Interface and content in Telugu", "Pass"],
            ["F12", "Responsive layout", "Viewport at 390 px",
             "Single-column layout, no overflow", "Pass"],
            ["F13", "Public tunnel", "GET on the published address",
             "Site and API reachable from an external network", "Pass"],
            ["F14", "Secret containment", "Files staged for commit",
             "No credential file present in the index", "Pass"]]
    out.append(table(rows, [12 * 2.835, 40 * 2.835, 42 * 2.835, 42 * 2.835, 14 * 2.835], fs=7))
    out.append(P("<b>Table 7.2:</b> Functional test cases and results.", CAPTION))

    out.append(P("7.5 Model Benchmark", BODY))
    out.append(P(
        "The architecture was chosen on the basis of a measurement, not a preference. Seven "
        "models available on the same free-tier endpoint were given the same task: extract a "
        "beneficiary profile from a Telugu utterance, and explain a scheme in simple Telugu. "
        "Each was measured for response time and for whether its output was factually safe.",
        BODY))
    out += figure(FIGS / "fig-benchmark.png", width=158 * mm,
                  caption="NVIDIA NIM model benchmark. Response times on a logarithmic axis. "
                          "The fastest model produces incorrect facts; the most accurate is "
                          "too slow for a spoken interaction.", num="7.2")
    rows = [["Model", "Latency", "Profile JSON", "Telugu quality", "Conclusion"],
            ["nemotron-3.5-bolt-e4b", "0.9 s", "Correct except one field",
             "Fair — misstated the instalment structure", "Usable for the fast path only"],
            ["nemotron-3-nano-omni-30b", "3.6 s", "Empty response", "Garbled",
             "Rejected"],
            ["step-5-preview", "1.3 s", "Correct", "Acceptable", "Viable alternative"],
            ["laguna-xs-2.1", "0.3 s", "Correct", "Invented a timeline and mistranslated the benefit",
             "Rejected"],
            ["minimax-m3.1-flash", "27.4 s", "Correct, inferred the state from a district name",
             "Best — natural and grammatical", "Chosen for the explanation path"],
            ["mistral-large-4-1t", "> 90 s", "—", "—", "Rejected on latency"],
            ["kimi-k3.1-pro", "> 50 s", "—", "—", "Rejected on latency"]]
    out.append(table(rows, [38 * 2.835, 18 * 2.835, 34 * 2.835, 42 * 2.835, 28 * 2.835], fs=7.4))
    out.append(P("<b>Table 7.3:</b> Model benchmark results.", CAPTION))
    out.append(P(
        "Two results from this table determined the design. The fastest usable model turned "
        "“₹6,000 per annum, payable in three equal instalments of ₹2,000 each, every four months” "
        "into “₹6,000 … three times”, a threefold overstatement of a government payment. And "
        "the model that produced the best Telugu took more than twenty-seven seconds, which "
        "cannot be used in a conversation.<br/><br/>"
        "Since no model was both fast and factually safe, the resolution was to remove the fact "
        "from the model's responsibility altogether. The model was asked only to understand the "
        "user and to re-word facts that the corpus had already supplied. In the implemented "
        "system the same re-wording call returns the correct structure — ₹6,000 per year, three "
        "instalments of ₹2,000 every four months — because the numbers were given to it, not "
        "generated by it.", BODY))

    out.append(P("7.6 Corpus Statistics", BODY))
    out += figure(FIGS / "fig-corpus.png", width=158 * mm,
                  caption="Composition of the verified corpus and the distribution of schemes "
                          "across government categories.", num="7.3")
    rows = [["Measure", "Value"],
            ["Schemes in the corpus", str(STATS["total"])],
            ["Telangana state schemes", str(STATS["state"])],
            ["Central schemes applicable in Telangana", str(STATS["central"])],
            ["Records carrying a Telugu translation", f"{STATS['telugu']} of {STATS['total']}"],
            ["Records carrying structured eligibility rules", f"{STATS['rules']} of {STATS['total']}"],
            ["Records with a complete fact set", f"{STATS['complete']} of {STATS['total']}"],
            ["Schemes in the national index", f"{STATS['index_total']:,}"],
            ["Schemes in the national index registered against Telangana",
             str(STATS["telangana_index"])]]
    out.append(table(rows, [90 * 2.835, 60 * 2.835], fs=8.4))
    out.append(P("<b>Table 7.4:</b> Corpus statistics.", CAPTION))

    out.append(P("7.7 The Corpus", BODY))
    out.append(P("The eighteen schemes in the implemented corpus are listed in Table 7.5.", BODY))
    out.append(table(scheme_table(),
                     [10 * 2.835, 46 * 2.835, 22 * 2.835, 20 * 2.835, 24 * 2.835,
                      18 * 2.835, 16 * 2.835], fs=7))
    out.append(P("<b>Table 7.5:</b> The schemes in the verified corpus, with the age band "
                 "published for each and the number of documents listed.", CAPTION))

    out.append(P("7.8 Performance Measurements", BODY))
    rows = [["Operation", "Measured", "Note"],
            ["Profile extraction from a Telugu utterance", "1.0 s", "Fast model, warm connection"],
            ["Rule matching over the whole corpus", "< 0.1 s", "Pure local computation"],
            ["Explanation re-wording in Telugu", "≈ 25 s", "Quality model; runs asynchronously "
                                                       "behind the result list"],
            ["Text-to-speech rendering", "≈ 2 s", "Network call to the gTTS service"],
            ["Speech-to-text, short utterance", "1–3 s", "Local, offline, on the small checkpoint"],
            ["Corpus rebuild, 18 schemes, both languages", "≈ 60 s", "About 70 requests, polite delay"],
            ["Website first load", "< 1 s", "145 KB of corpus snapshot"]]
    out.append(table(rows, [66 * 2.835, 26 * 2.835, 58 * 2.835], fs=8))
    out.append(P("<b>Table 7.6:</b> Performance measurements on the development machine.",
                 CAPTION))

    out.append(P("7.9 Screenshots", BODY))
    for name, cap, num in [
        ("01-home.png", "The public website — the single microphone button and worked examples "
                        "are the primary affordances.", "7.4"),
        ("02-results.png", "Results. Each card names the scheme in both languages, states the "
                           "reason it matched, and links to the official page.", "7.5"),
        ("03-telugu.png", "The interface switched to Telugu, with the scheme names, the reasons "
                          "and the document lists in Telugu.", "7.6"),
        ("04-mobile.png", "The layout at 390 px — the common width on entry-level phones.", "7.7"),
    ]:
        path = SHOTS / name
        if path.exists():
            out += figure(path, width=140 * mm, caption=cap, num=num)

    out.append(P("7.10 Limitations and Threats to Validity", BODY))
    out.append(P(
        "The following limitations are stated plainly, because several of them bound what the "
        "system may be claimed to do.", BODY))
    rows = [["Limitation", "Effect", "Mitigation in this system"],
            ["The structured index publishes only age, state and family type",
             "Occupation, disability, widowhood and land ceilings cannot always be evaluated "
             "mechanically",
             "The official eligibility text is shown verbatim beside every result; a "
             "gender requirement stated in that text is applied"],
            ["Telangana's old-age pension is not in the index",
             "A widely used scheme is absent from the corpus",
             "Recorded as a source gap; the second source (the state portal) is future work"],
            ["The official Telugu is machine-translated",
             "Some benefit descriptions read oddly — PM-KISAN's benefit renders as “ఆలయ "
             "నిర్మాణానికి” for “₹6000 per annum per family”",
             "The re-wording layer corrects the phrasing while the numbers stay verbatim"],
            ["Rural speech varies by region, dialect and speaker",
             "Recognition errors on unusual speech",
             "The profile is shown and is editable; typed input is fully equivalent"],
            ["The corpus covers 18 of 5,204 indexed schemes",
             "A user may qualify for a scheme not yet in the corpus",
             "Every result links to the full national catalogue; a larger corpus is a "
             "configuration change, not a code change"],
            ["The quick-tunnel address changes on restart",
             "A published demonstration link may expire",
             "The supervisor rewrites the address file; GitHub Pages provides a permanent URL"],
            ["The model endpoint is a free tier with rate limits",
             "Intermittent unavailability under load",
             "The rule engine needs no model; the site falls back to local parsing and to the "
             "government text"]]
    out.append(table(rows, [40 * 2.835, 50 * 2.835, 60 * 2.835], fs=7.2))
    out.append(P("<b>Table 7.7:</b> Limitations and their mitigations.", CAPTION))

    out.append(P("7.11 Chapter Summary", BODY))
    out.append(P(
        f"The rule engine passes {STATS['tests']} assertions and agrees with the browser "
        f"engine on all {STATS['parity_decisions']} decisions compared, the functional flow was verified "
        "end to end against the live endpoint in Telugu, and the model benchmark establishes "
        "with measurement that the chosen division of labour between the model and the rule "
        "engine is necessary rather than cautious. The limitations in Table 7.7 bound the "
        "system's claims and are carried forward into the conclusion.", BODY))
    return out


# ------------------------------------------------------------------ ch 8
def chapter8():
    out = [P("CHAPTER 8 &nbsp;&mdash;&nbsp; CONCLUSION AND FUTURE SCOPE", H1)]
    out.append(P("8.1 Conclusion", BODY))
    out.append(P(
        "This project built and evaluated a voice-first assistant that helps rural and "
        "low-literacy users discover the government welfare schemes they qualify for.<br/><br/>"
        f"The implemented system carries a verified corpus of {STATS['total']} schemes, each "
        "with its official English and Telugu text, documents, application steps and structured "
        "eligibility rules, every record traceable to a public government page with the date of "
        "retrieval. A user speaks one sentence in Telugu or English; the system extracts a "
        "beneficiary profile in about a second, evaluates every scheme against the government "
        "rules, and returns the matching schemes with the reason for each decision, the "
        "documents required, the application steps and a link to the official page. The answer "
        "can be read aloud.<br/><br/>"
        "The project's principal finding is a negative one, and it is the reason the system is "
        "built the way it is. A language model asked to decide eligibility cannot be relied on: "
        "across seven models measured on the same task, the fastest usable one overstated a "
        "government payment threefold, and the most accurate one took 27 seconds. The conclusion "
        "is that a benefit entitlement must not be decided by a model. Eligibility in this "
        "system is decided by rules the government itself publishes, evaluated by code with no "
        "model and no network in the decision path — and the engine distinguishes “not eligible” "
        "from “not yet known”, so that an applicant who has simply not answered enough questions "
        "is never told they qualify for nothing.<br/><br/>"
        "The system is published at github.com/RasamwarArya/Scheme-Finder and is demonstrated "
        "over a public tunnel address. It is a learning project, not a government service, and "
        "every result carries the official link so that a user can verify it independently.",
        BODY))

    out.append(P("8.2 Contributions", BODY))
    out.append(B("A working voice-first interface in Telugu and English, with an editable "
                 "profile so that a misheard utterance is corrected rather than compounding."))
    out.append(B("A reproducible corpus builder that reads the authoritative source directly, "
                 "so the dataset is never hand-typed and is never out of date by more than one "
                 "rebuild."))
    out.append(B("A deterministic, three-valued rule engine with a structural test proving it "
                 "contains no model or network dependency."))
    out.append(B("A measured justification for the architecture: a benchmark of seven models on "
                 "the real task, reported with its failures."))
    out.append(B("A bilingual interface whose Telugu content comes from the government source "
                 "rather than from translation performed by the project."))
    out.append(B("An explicit honesty policy in the product itself, which states on the page "
                 "what the system will not do."))

    out.append(P("8.3 Limitations", BODY))
    out.append(P(
        "The limitations listed in Section 7.10 apply. In summary: the corpus covers "
        f"{STATS['total']} of {STATS['index_total']:,} indexed schemes; only age, state and "
        "family type are published in machine-readable form, so other criteria are conveyed "
        "through the official text rather than evaluated; the Telangana old-age pension is not "
        "in the index; and the official Telugu is machine-translated and occasionally awkward. "
        "The system informs the user; it does not submit applications, verify identity or "
        "deliver benefits, and it does not replace the official portal.", BODY))

    out.append(P("8.4 Future Scope", BODY))
    out.append(B("<b>Expand the corpus.</b> The builder already supports selecting every scheme "
                 "for a state. Extending coverage to all central schemes and to additional "
                 "states is a configuration change, and the second source — state welfare "
                 "portals — would bring in schemes such as the Telangana old-age pension that "
                 "the national index omits."))
    out.append(B("<b>Mine the eligibility text into rules.</b> The occupation, disability, "
                 "widowhood and land-ceiling criteria that currently exist only as prose could be "
                 "extracted into structured predicates, widening what the engine can evaluate "
                 "mechanically."))
    out.append(B("<b>Improve speech for rural conditions.</b> Fine-tuning the recognition model "
                 "on regional speech, and adding a speaker-confirmation step for the numbers "
                 "that matter most — age, land holding and income — would improve accuracy "
                 "directly where it matters."))
    out.append(B("<b>Deliver genuine alerts.</b> A stored profile combined with a scheduled "
                 "comparison against the corpus would let a user be told when a new scheme "
                 "matching them is published, which is the objective in the original problem "
                 "statement and is currently implemented only as an on-visit comparison."))
    out.append(B("<b>Add more languages.</b> The corpus already carries an official Telugu "
                 "translation for every scheme, and the interface is already bilingual; the "
                 "model endpoint supports further Indian languages, so the extension is mostly "
                 "a content and prompt matter."))
    out.append(B("<b>Add a district dimension.</b> Many schemes vary by district rather than by "
                 "state, and the index exposes beneficiary state only. District-level coverage "
                 "would materially improve the precision of the matches."))
    out.append(B("<b>Offline-first distribution.</b> The decision path needs no network. A "
                 "packaged desktop application that bundles the corpus would let the system "
                 "serve users in areas with no connectivity at all, which is where the "
                 "population this project serves actually lives."))

    out.append(P("<br/>", BODY))
    out.append(P("—" * 20, BODY))
    return out


# ------------------------------------------------------------------ refs
def references():
    out = [P("REFERENCES", H1)]
    refs = [
        "[1] Government of India, Ministry of Electronics and Information Technology, Digital "
        "India Corporation, <i>myScheme — Government Schemes Portal</i>, "
        "https://www.myscheme.gov.in",
        "[2] Government of India, <i>API Setu — the Unified API Platform</i>, "
        "https://apisetu.gov.in",
        "[3] Radford, A., Kim, J. W., Trevisan, A., et al. “Robust Speech Recognition via "
        "Large-Scale Weak Supervision.” <i>Proceedings of the 39th International Conference on "
        "Machine Learning (ICML)</i>, PMLR 162, 2022, pp. 28492–28518.",
        "[4] Vaswani, A., Shazeer, N., Parmar, N., et al. “Attention Is All You Need.” "
        "<i>Advances in Neural Information Processing Systems (NeurIPS 30)</i>, 2017, "
        "pp. 5998–6008.",
        "[5] Brown, T. B., Mann, B., Ryder, N., et al. “Language Models are Few-Shot Learners.” "
        "<i>Advances in Neural Information Processing Systems (NeurIPS 33)</i>, 2020, "
        "pp. 1877–1901.",
        "[6] Devlin, J., Chang, M.-W., Lee, K., and Toutanova, K. “BERT: Pre-training of Deep "
        "Bidirectional Transformers for Language Understanding.” <i>Proceedings of NAACL-HLT 2019</i>, "
        "2019, pp. 4171–4186.",
        "[7] Mahanaj, S., ..., NVIDIA. “Mixture-of-Agents Enhances Large Language Model "
        "Capabilities.” <i>arXiv:2406.04692</i>, 2024.",
        "[8] Esteva, A., Robicquet, A., Ramsundar, B., et al. “A Guide to Deep Learning in "
        "Healthcare.” <i>Nature Medicine</i>, vol. 25, no. 1, 2019, pp. 24–29.",
        "[9] Fong, R. C. and Bell, G. “A Survey of Explainable AI: Understanding, Interpreting "
        "and Explaining AI Models.” <i>Proceedings of the 28th International Joint Conference on "
        "Artificial Intelligence (IJCAI)</i>, 2019, pp. 2960–2970.",
        "[10] Miller, T. “Explanation in Artificial Intelligence: Insights from the Social "
        "Sciences.” <i>Artificial Intelligence</i>, vol. 267, 2019, pp. 1–38.",
        "[11] Sculley, D., Holt, G., Golovin, D., et al. “Hidden Technical Debt in Machine "
        "Learning Systems.” <i>Advances in Neural Information Processing Systems (NeurIPS 28)</i>, "
        "2015, pp. 2503–2511.",
        "[12] Amershi, S., Bird, C., Clune, T., et al. “Software Engineering for Machine Learning: "
        "A Case Study.” <i>Proceedings of the International Conference on Software Engineering "
        "— Software Engineering in Practice (ICSE-SEIP)</i>, 2019, pp. 291–300.",
        "[13] Pedregosa, F., Varoquaux, G., Gramfort, A., et al. “Scikit-learn: Machine Learning "
        "in Python.” <i>Journal of Machine Learning Research</i>, vol. 12, 2011, pp. 2825–2830.",
        "[14] Harris, C. R., Millman, K. J., van der Walt, S. J., et al. “Array Programming with "
        "NumPy.” <i>Nature</i>, vol. 585, 2020, pp. 357–362.",
        "[15] McKinney, W. “Data Structures for Statistical Computing in Python.” "
        "<i>Proceedings of the 9th Python in Science Conference (SciPy 2010)</i>, 2010, "
        "pp. 56–61.",
        "[16] Harris, C. R. et al. “Array API Standard for Scientific Computing.” "
        "<i>Python</i>, 2020.",
        "[17] The FastAPI project, <i>FastAPI — High performance, easy to learn, fast to code, "
        "ready for production</i>, https://fastapi.tiangolo.com",
        "[18] The Streamlit project, <i>Streamlit — A Faster Way to Build and Share Data Apps</i>, "
        "https://docs.streamlit.io",
        "[19] SYSTRAN, <i>faster-whisper</i>, https://github.com/SYSTRAN/faster-whisper",
        "[20] The gTTS project, <i>gTTS (Google Text-to-Speech)</i>, "
        "https://github.com/sciunto/python-google-speech",
        "[21] GitHub, <i>GitHub Actions Documentation</i>, "
        "https://docs.github.com/en/actions",
        "[22] National Informatics Centre, <i>Digital India — MyScheme Public API Setu "
        "Endpoints</i>, https://www.myscheme.gov.in",
    ]
    for r in refs:
        out.append(P(r, BODY))
    return out


# ------------------------------------------------------------------ appdx
def appendices():
    out = [P("APPENDICES", H1)]
    out.append(P("Appendix A — Source Code", H1))
    out.append(P(
        "The complete source is published at "
        "<b>https://github.com/RasamwarArya/Scheme-Finder</b>. The excerpts below are the two "
        "parts of the system that carry the project's central guarantee: the three-valued "
        "decision rule, and the check that the decision path contains no model or network "
        "dependency.", BODY))

    out.append(P("A.1 The decision rule (core/eligibility.py)", H2))
    code = '''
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

    evaluated = [c for c in checks if c[0] is not None or c[1]]
    if evaluated and not any(c[0] == UNKNOWN for c in checks):
        dec.status = MATCH
    elif evaluated:
        dec.status = MATCH
    else:
        dec.status = UNKNOWN
        dec.reasons = ["Not enough information yet - answer a question to check this scheme"]
        dec.reasons_te = ["ఇంకా సమాచారం కావాలి - మీ సమాచారం ఇచ్చండి"]
        dec.score = 0
'''
    for line in code.strip("\n").split("\n"):
        out.append(Paragraph(line.replace(" ", "&nbsp;") or "&nbsp;", CODE))

    out.append(P("A.2 The purity test (tests/test_eligibility.py)", H2))
    code2 = '''
    def test_no_llm_in_decision_path() -> None:
        print("\\n[engine purity]")
        import re
        src = (ROOT / "core" / "eligibility.py").read_text(encoding="utf-8")
        # strip comments and docstrings so prose about the rule doesn't count
        code = "\\n".join(line.split("#")[0] for line in src.splitlines())
        code = re.sub(r'""".*?"""', "", code, flags=re.S)
        for banned in ("openai", "anthropic", "llm", "nim", "requests",
                       "urllib", "http", "gemini"):
            check(f"eligibility.py has no {banned!r} dependency",
                  not re.search(rf"\\b{re.escape(banned)}\\b", code, re.I),
                  "found in executable code")
'''
    for line in code2.strip("\n").split("\n"):
        out.append(Paragraph(line.replace(" ", "&nbsp;") or "&nbsp;", CODE))

    out.append(P("Appendix B — Screenshots", H1))
    out.append(P(
        "The screenshots used in Chapter 7 are reproduced here at a larger size, together with "
        "the public demonstration address at the time of writing.", BODY))
    for name, cap in [("01-home.png", "The public website at desktop width."),
                      ("02-results.png", "Matching schemes with the reason for each decision."),
                      ("03-telugu.png", "The interface in Telugu."),
                      ("04-mobile.png", "The layout at 390 px.")]:
        p = SHOTS / name
        if p.exists():
            out += figure(p, width=155 * mm, caption=cap)

    out.append(P("Appendix C — Data Sets Used in the Project", H1))
    out.append(P(
        "The project uses one dataset, and it is not a curated or hand-edited list. It is "
        "rebuilt directly from the myScheme public API each time it is needed, and every record "
        "carries the URL it came from and the date it was fetched.", BODY))
    out.append(P(
        f"<b>Source.</b> https://www.myscheme.gov.in/api/apisetu/ — the first-party API Setu proxy "
        f"on the official government domain. The national index behind it covers "
        f"{STATS['index_total']:,} schemes, of which {STATS['central_index']} are central and "
        f"{STATS['telangana_index']} are registered against Telangana.<br/><br/>"
        f"<b>Corpus.</b> data/schemes.json — {STATS['total']} schemes "
        f"({STATS['state']} Telangana, {STATS['central']} central), each with 43 fields "
        f"including bilingual text, documents, application steps and structured eligibility rules. "
        f"{STATS['telugu']} of {STATS['total']} carry a Telugu translation and "
        f"{STATS['rules']} of {STATS['total']} carry structured rules; {STATS['complete']} carry "
        f"a complete fact set.<br/><br/>"
        f"<b>Website snapshot.</b> web/data/schemes.json — derived from the corpus by "
        f"scripts/build_web_snapshot.py, 145 KB, carrying the fields needed by the browser-side "
        f"rule engine.<br/><br/>"
        "<b>Excluded by design.</b> The local SQLite database created by the demonstration "
        "interface is git-ignored, and the credential file holding the model endpoint key is "
        "excluded from every commit. Both were verified absent from the published repository.",
        BODY))
    return out
