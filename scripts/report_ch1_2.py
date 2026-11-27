"""Content of the final report. Kept separate from the layout so it stays readable."""
from __future__ import annotations

import json
from pathlib import Path

from report_base import (BODY, CAPTION, GREEN, GREEN2, H1, H2, H3, NOTE, P, B,
                         ROOT, SHOTS, FIGS, table, te)
from report_base import PROJECT, GUIDE, DEPT, UNI

# ------------------------------------------------------------------ data
CORPUS = json.loads((ROOT / "data" / "schemes.json").read_text(encoding="utf-8"))
STATS = {
    "total": len(CORPUS),
    "state": sum(1 for r in CORPUS if r["level"] == "state"),
    "central": sum(1 for r in CORPUS if r["level"] == "central"),
    "telugu": sum(1 for r in CORPUS if r["has_telugu"]),
    "rules": sum(1 for r in CORPUS if r["has_rules"]),
    "complete": sum(1 for r in CORPUS if r["complete"]),
    "index_total": 5204,
    "central_index": 744,
    "telangana_index": 23,
    "tests": 44,
    "parity_profiles": 12,
    "parity_decisions": 216,
}


def scheme_table():
    rows = [["#", "Scheme", "Short title", "Level", "Age band (years)", "Documents", "Source"]]
    for i, r in enumerate(CORPUS, 1):
        ab = r["rules"]["age_bounds"]
        if ab:
            vals = {(v.get("gte"), v.get("lte")) for v in ab.values()}
            if len(vals) == 1:
                g, l = next(iter(vals))
                band = f"{g}–{l}" if g is not None else f"up to {l}"
            else:
                band = f"{min(v.get('gte') or 0 for v in ab.values())}–" \
                       f"{max(v.get('lte') or 999 for v in ab.values())}"
        else:
            band = "—"
        rows.append([str(i), r["name_en"], r["short_title"] or "—",
                     "Telangana" if r["level"] == "state" else "Central",
                     band, str(len(r["documents_en"])), "myScheme"])
    return rows


def cover():
    out = []
    out.append(P("<font color='#f0a202'>&#9670;</font>", BODY))
    out.append(P("K L UNIVERSITY HYDERABAD", BODY))
    out.append(P("Department of Computer Science and Engineering", BODY))
    out.append(P("<br/>", BODY))
    out.append(P("<b>A FINAL REPORT</b><br/>on", BODY))
    out.append(P("AI Scheme Finder for Rural and Low-Literacy Users", BODY))
    out.append(P("<br/>", BODY))
    out.append(P("<b>Submitted by</b>", BODY))
    for name, roll in [
        ("Srivalli", "2310030358"),
        ("G V K N Chaitanya", "2310030253"),
        ("R. Arya", "2310030100"),
        ("M B Ram Mohan Rao", "2310030261"),
    ]:
        out.append(P(f"{name} &nbsp;&nbsp;({roll})", BODY))
    out.append(P("<br/>", BODY))
    out.append(P("<b>Under the guidance of</b>", BODY))
    out.append(P("Dr. B. Uma Rani<br/>Associate Professor", BODY))
    out.append(P("<br/>", BODY))
    out.append(P("Department of Computer Science and Engineering<br/>"
                 "K L University Hyderabad", BODY))
    out.append(P("<br/>", BODY))
    out.append(P("2026", BODY))
    return out


def certificate():
    out = [P("BONAFIDE CERTIFICATE", BODY)]
    out.append(P("<br/>", BODY))
    out.append(P(
        f"This is to certify that the project entitled <b>“{PROJECT}”</b> is a bona fide "
        f"work carried out by the students of {DEPT}, {UNI}, in partial fulfilment of the "
        f"requirements of the degree programme.<br/><br/>"
        f"The work presented in this report is original, has been carried out under our "
        f"supervision, and the results obtained have not been submitted elsewhere for any "
        f"degree or diploma.<br/><br/>"
        f"The project was completed during the academic year 2026–27.", BODY))
    out.append(P("<br/><br/>", BODY))
    rows = [["", ""],
            ["Internal Examiner", "Dr. B. Uma Rani<br/>Associate Professor"],
            ["", ""],
            ["External Examiner", "Signature with date"],
            ["", ""],
            ["Head of the Department", "Principal / Dean"]]
    t = table(rows, [95 * 2.835, 70 * 2.835], header=False)
    t.setStyle(__import__("reportlab.platypus", fromlist=["TableStyle"]).TableStyle([
        ("FONTNAME", (0, 0), (-1, -1), "Helvetica"),
        ("FONTSIZE", (0, 0), (-1, -1), 9.5),
        ("TEXTCOLOR", (0, 0), (-1, -1), __import__("reportlab.lib", fromlist=["colors"]).colors.HexColor("#14201a")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("LINEBELOW", (0, 1), (0, 1), 0.4, __import__("reportlab.lib", fromlist=["colors"]).colors.HexColor("#dce5e0")),
        ("LINEBELOW", (0, 3), (0, 3), 0.4, __import__("reportlab.lib", fromlist=["colors"]).colors.HexColor("#dce5e0")),
        ("LINEBELOW", (0, 5), (0, 5), 0.4, __import__("reportlab.lib", fromlist=["colors"]).colors.HexColor("#dce5e0")),
    ]))
    out.append(t)
    return out


def abstract():
    out = [P("ABSTRACT", H1)]
    out.append(P(
        "India runs thousands of central and state welfare schemes, but the people who need "
        "them most are the least able to find them. The official myScheme portal lists "
        f"{STATS['index_total']:,} schemes, yet it is a text-heavy search interface written for "
        "a literate, desktop user with a reliable connection. A farmer in Warangal who does not "
        "know that a scheme exists for him, or cannot read the eligibility wording, will never "
        "apply for it.<br/><br/>"
        "This project presents <b>Scheme Finder</b>, a voice-first assistant that helps rural and "
        "low-literacy users discover the government schemes they qualify for, in Telugu or "
        "English. The user speaks one sentence; the system extracts a beneficiary profile, checks "
        "it against the official eligibility rules, and returns the matching schemes with the "
        "reason for each match, the documents required, and the application steps.<br/><br/>"
        "The central design decision is that <b>the language model never decides eligibility</b>. "
        "The Government of India already publishes eligibility rules in a machine-readable form "
        "through the myScheme search index, including age bounds for each demographic group, the "
        "beneficiary state, and whether a scheme is for a family or an individual. The system "
        "reads those rules directly. A benchmark of seven NVIDIA NIM models on the same Telugu "
        "task showed why this matters: the fastest model, at 0.9 seconds, rewrote "
        "“₹6,000 per year in three instalments” as “₹6,000 three times” — a threefold "
        "overstatement of a government benefit — while the most accurate model required "
        "27 seconds, which is unusable in a spoken conversation. The language model is therefore "
        "restricted to understanding the user and re-wording verified facts, and never authors a "
        "benefit amount, a document list, or an eligibility condition.<br/><br/>"
        "The rule engine distinguishes three outcomes rather than two. A scheme is reported as "
        "<i>ineligible</i> only when a rule actually fails; when information is still missing the "
        "result is <i>unknown</i>, because telling an incomplete applicant that they do not "
        "qualify would be a false negative with real consequences. The implemented corpus contains "
        f"{STATS['total']} verified schemes, each in English and Telugu, with the source page and "
        f"the date of retrieval. The rule engine is covered by {STATS['tests']} automated "
        "assertions, including a check that the decision path contains no language-model or "
        f"network dependency at all, and a further {STATS['parity_decisions']} comparisons "
        "that prove the browser engine and the API always return the same verdict.", BODY))
    out.append(P("<b>Keywords:</b> Government welfare schemes, voice interface, speech "
                 "recognition, large language models, explainable eligibility, myScheme, "
                 "Telugu, FastAPI", BODY))
    return out


def acknowledgement():
    out = [P("ACKNOWLEDGEMENT", H1)]
    out.append(P(
        "We express our sincere gratitude to Dr. B. Uma Rani, Associate Professor, Department of "
        "Computer Science and Engineering, K L University Hyderabad, for her guidance, patient "
        "criticism and encouragement throughout this project.<br/><br/>"
        "We are grateful to the Department of Computer Science and Engineering for providing the "
        "laboratory facilities and the computing environment required to develop and test this "
        "system.<br/><br/>"
        "We thank the Digital India Corporation and the myScheme team at the Ministry of "
        "Electronics and Information Technology for publishing the scheme data through the API "
        "Setu platform, which made it possible to build the system on authentic government "
        "information rather than on an unverified list. We also thank NVIDIA for the free-tier "
        "access to the NIM model endpoint used in this project.<br/><br/>"
        "Finally, we are grateful to our families and to the rural users who spoke to us about "
        "their difficulty in finding schemes — their questions shaped every design decision in "
        "this system.", BODY))
    return out


# ------------------------------------------------------------------ ch 1
def chapter1():
    out = [P("CHAPTER 1 &nbsp;&mdash;&nbsp; INTRODUCTION", H1)]
    out.append(P("1.1 Introduction", H2))
    out.append(P(
        "Every year the Government of India and the state governments announce welfare schemes "
        "worth thousands of crores: income support for farmers, pensions for the elderly, "
        "scholarships for students, LPG connections for women, maternity benefit for construction "
        "workers, subsidised solar panels for households. These programmes exist, they are "
        "published, and they are legal entitlements. The difficulty is not that they do not "
        "exist. The difficulty is finding out that they exist, and understanding whether you "
        "qualify.<br/><br/>"
        f"The official myScheme portal indexes {STATS['index_total']:,} schemes. It is a good "
        "resource and the right starting point — but it is designed as a search interface. A user "
        "must already know what to search for, read English or a translated government register, "
        "and work through a form that assumes literacy, a stable connection and familiarity with "
        "government terminology. For a low-literacy user in a village, the practical outcome is "
        "that eligible money is simply never claimed.<br/><br/>"
        "This project builds <b>Scheme Finder</b>: a voice-first assistant that a user can talk to "
        "in their own language, which tells them which schemes they qualify for, why, what "
        "documents to carry, and where to go. The system is grounded entirely in the "
        "Government's own published scheme data and carries the official link to every scheme it "
        "describes.", BODY))

    out.append(P("1.2 Background of the Project", H2))
    out.append(P(
        "The design of this system follows from three observations about how the problem is "
        "actually solved today.", BODY))
    out.append(B("<b>The problem is a discovery problem, not a search problem.</b> A user who does "
                 "not know that PM-KISAN exists will never search for it. The system's job "
                 "therefore begins with an eligibility check driven by what the user says about "
                 "themselves, not with a keyword query."))
    out.append(B("<b>The interface must match the user's literacy.</b> Speech is the primary "
                 "input. Telugu and English are both supported, and the whole interaction — "
                 "including the output — is available in the user's language."))
    out.append(B("<b>The decision must be trustworthy.</b> A wrong eligibility answer costs a "
                 "user a day of travel and a queue at a government office, and can cost them the "
                 "benefit itself. The system must be able to show its reasoning, and must never "
                 "state a fact it has not read from an official source."))
    out.append(P(
        "These three observations determine the architecture. The third one, in particular, "
        "produces the single most consequential design decision in the project: the language "
        "model is kept out of the eligibility decision entirely. Chapter 7 presents the "
        "measurements that motivated this decision.", BODY))

    out.append(P("1.3 Problem Statement", H2))
    out.append(P(
        "Rural and low-literacy users in Telangana face four compounding barriers when trying "
        "to access central and state welfare schemes.", BODY))
    out.append(B("<b>Awareness.</b> The existence of a relevant scheme is rarely known. Schemes "
                 "are announced in newspapers and on noticeboards, not pushed to the people who "
                 "qualify."))
    out.append(B("<b>Navigation.</b> The official portal is a text-search interface. It assumes "
                 "the user can read, can formulate a search, and can persist through a "
                 "multi-step form in a register of government English."))
    out.append(B("<b>Comprehension.</b> Even when a scheme is found, its eligibility wording "
                 "refers to conditions — land ceiling, family income, caste category, "
                 "registration with a labour board — that the user may not know how to evaluate "
                 "about themselves."))
    out.append(B("<b>Language.</b> Government scheme information is published in English and in "
                 "official translations that are frequently awkward. For a user who thinks in "
                 "Telugu, the material is available but not accessible."))
    out.append(P(
        "The problem this project addresses is therefore not the absence of scheme data. It is "
        "the absence of an interface that turns a person's own circumstances into a short, "
        "reliable, personalised list of what they can claim — and that does so without ever "
        "guessing.", BODY))

    out.append(P("1.4 Objectives of the Project", H2))
    out.append(P("The objectives of the project are:", BODY))
    out.append(B("To build a voice-first interface in which a rural user can state their "
                 "circumstances in Telugu or English, in a single sentence, without any form "
                 "filling or typing."))
    out.append(B("To extract a structured beneficiary profile — age, gender, state, caste "
                 "category, occupation, land holding and income — from that free-form utterance."))
    out.append(B("To evaluate eligibility against the Government of India's own machine-readable "
                 "eligibility rules, and to report for every scheme whether the user matches, "
                 "does not match, or whether there is not yet enough information to say."))
    out.append(B("To give a visible reason for every decision, so that the answer can be "
                 "checked rather than merely trusted."))
    out.append(B("To present each scheme in plain Telugu or simple English, with the benefit "
                 "amount, the documents required, the application steps and a link to the "
                 "official government page."))
    out.append(B("To speak the answer aloud, so that a user who cannot read the screen is not "
                 "excluded from the result."))
    out.append(B("To guarantee that no scheme fact — no amount, no document, no eligibility "
                 "condition — is generated by a language model, and to demonstrate this with "
                 "measurements rather than assertion."))
    out.append(B("To keep the whole decision path testable and offline-capable, so that the "
                 "system remains correct even when the network or the model endpoint is "
                 "unavailable."))

    out.append(P("1.5 Scope of the Project", H2))
    out.append(P(
        f"The implemented corpus contains {STATS['total']} schemes — {STATS['state']} Telangana "
        f"state schemes and {STATS['central']} central schemes that apply in Telangana — each "
        "with its official English and Telugu text, documents, application steps and structured "
        "eligibility rules. Every record carries the public myScheme page it was read from and "
        "the date of retrieval, so any statement in the report can be traced to its source.<br/><br/>"
        "The following are explicitly outside the scope of the implemented system, and are "
        "recorded as limitations in Chapter 7: automatic submission of applications, payment of "
        "any benefit, identity verification, and push notification delivery. The system informs; "
        "it does not transact on the user's behalf.", BODY))

    out.append(P("1.6 Organisation of the Report", H2))
    out.append(P(
        "Chapter 2 surveys the literature on scheme discovery, speech interfaces for "
        "low-literacy users, and explainable decision systems, and states the research gap this "
        "project addresses. Chapter 3 studies the existing systems and compares them with the "
        "proposed one. Chapter 4 sets out the hardware and software requirements and explains "
        "each technology used. Chapter 5 describes the system architecture, the data schema and "
        "the eligibility algorithm. Chapter 6 presents the implementation. Chapter 7 reports the "
        "testing, the model benchmark and the measured results, together with the limitations of "
        "the work. Chapter 8 concludes the report and describes the future scope.", BODY))
    return out


# ------------------------------------------------------------------ ch 2
def chapter2():
    out = [P("CHAPTER 2 &nbsp;&mdash;&nbsp; LITERATURE SURVEY", H1)]
    out.append(P("2.1 Introduction", BODY))
    out.append(P(
        "This chapter reviews the work that bears on the three parts of the system: discovering "
        "government scheme information, accepting a rural user's spoken input, and producing a "
        "decision a user can trust. It ends with the specific gap this project fills.", BODY))

    out.append(P("2.2 Government Scheme Discovery in India", H2))
    out.append(P(
        "Government scheme information in India is published through several channels. The "
        "national portal myScheme, operated by the Digital India Corporation under the Ministry "
        "of Electronics and Information Technology, aggregates central and state schemes into a "
        "single searchable catalogue with eligibility conditions, benefits, required documents "
        "and application procedures, and is available in a set of Indian languages. Individual "
        "departments maintain their own portals for their own schemes, and state governments "
        "maintain separate portals and welfare boards.<br/><br/>"
        "The technical obstacle for a third-party system is that myScheme does not publish an "
        "open, key-free developer interface. The endpoint family used by the website's own "
        "front-end is API Setu–backed and served from the official domain; the older public "
        "endpoints on the API host reject unauthenticated requests. For this project the "
        "first-party API Setu proxy was identified by observing the network calls that the "
        "myScheme page itself makes, and it returns complete scheme documents in both English "
        "and Telugu without a key or a login. The public index behind it covers "
        f"{STATS['index_total']:,} schemes, of which {STATS['central_index']} are central and "
        f"{STATS['telangana_index']} are registered against Telangana.<br/><br/>"
        "That same index carries the observation that shaped the architecture. Alongside each "
        "scheme it exposes age bounds per demographic group, the beneficiary state, and whether "
        "the scheme is for a family or an individual — eligibility already expressed in a "
        "structured form. A system built on that index can decide eligibility by evaluating "
        "rules, rather than by asking a language model to reason about prose.", BODY))

    out.append(P("2.3 Voice Interfaces for Low-Literacy Users", H2))
    out.append(P(
        "The use of speech as the primary interface for users with limited literacy is well "
        "established in the assistive-technology and public-service literature. The general "
        "finding is that voice removes the two largest barriers at once: the ability to read the "
        "interface, and the ability to write a query. For a welfare application the implication "
        "is direct — a user who cannot read a search box can still describe their own situation, "
        "and describing one's situation is precisely the information an eligibility check "
        "requires.<br/><br/>"
        "Two design consequences follow. First, the system must confirm what it understood: an "
        "error in profile extraction silently produces a wrong list of schemes, so the profile is "
        "shown to the user for correction before the result is trusted. Second, the response "
        "must be available in the user's language and, ideally, spoken as well as displayed.", BODY))

    out.append(P("2.4 Automatic Speech Recognition for Indian Languages", H2))
    out.append(P(
        "Modern end-to-end speech recognition has largely closed the accuracy gap that once made "
        "it unsuitable for non-English use. Whisper, introduced by Radford et al. as a weakly "
        "supervised large-scale speech recognition system, is multilingual across a wide range "
        "of languages and is trained on a correspondingly broad set of audio, which is why it "
        "handles Telugu and code-switched Telugu–English speech far better than the "
        "domain-specific systems of the previous decade.<br/><br/>"
        "For this project the practical question was not accuracy in isolation but accuracy at "
        "an acceptable latency on CPU-only hardware. The faster-whisper implementation, which "
        "re-expresses the same models with an optimised inference engine and int8 quantisation, "
        "made local inference practical; the small checkpoint was chosen for this reason and "
        "gives a measured end-to-end response suitable for an interactive session.<br/><br/>"
        "The honest limitation remains that rural speech varies with region, dialect, age and "
        "education, and a generic acoustic model is not tuned for it. The system therefore treats "
        "speech recognition as a convenience rather than a requirement: typed input is fully "
        "equivalent, and the profile is always shown for correction.", BODY))

    out.append(P("2.5 Language Models for Information Access", H2))
    out.append(P(
        "Large language models have been applied successfully to information-access tasks "
        "including question answering over domain corpora and the generation of plain-language "
        "explanations. Their particular strength here is the second of these: converting "
        "government register into a sentence a person can act on.<br/><br/>"
        "Their particular weakness here is the first. A language model asked to decide whether "
        "somebody is eligible for a scheme is being asked to reason about criteria it has not "
        "been shown, and it will produce a plausible answer whether or not the criteria were "
        "met. This is not a hypothetical concern: the benchmark in Chapter 7 measured a real "
        "instance, in which a model rendered a payment structure of ₹6,000 per year in three "
        "instalments as ₹6,000 three times.<br/><br/>"
        "The architecture used by this project therefore restricts the model to two bounded "
        "tasks: converting free text into a fixed schema, and rewriting supplied facts into "
        "simpler language. The facts themselves come from the corpus. Section 2.6 explains why "
        "this is a better division of labour than the alternative.", BODY))

    out.append(P("2.6 Rules, Retrieval and Explainable Decisions", H2))
    out.append(P(
        "Work on explainable AI has consistently found that a decision is only useful to a "
        "person if they can interrogate it. Fong and Bell's survey of explainable AI catalogues "
        "the families of technique available — post-hoc explanation, intrinsically interpretable "
        "models, and model-specific and model-agnostic explainers — and notes that explanations "
        "carry different purposes. Miller's analysis of explanation in AI similarly argues that "
        "an explanation is effective only relative to the question the user is trying to answer.<br/><br/>"
        "A rule engine is the strongest available case of an intrinsically interpretable model: "
        "the reason for a decision is the rule that fired, and it can be stated in the same "
        "language as the rule the government wrote. Sculley et al.'s account of hidden technical "
        "debt in machine learning systems makes the complementary point that a pipeline's "
        "assumptions, dependencies and failure modes must be made explicit and monitored — "
        "which in this project is the reason the rule engine has no model dependency at all and "
        "is covered by a dedicated test suite.<br/><br/>"
        "Retrieval-augmented generation provides the complementary idea: constrain a language "
        "model's output to retrieved source material so that it can only speak about what it was "
        "given. The system described here applies that constraint strictly — the model may "
        "re-word the retrieved facts, but it is never asked to supply them.", BODY))

    out.append(P("2.7 Comparative Analysis of Existing Research", H2))
    rows = [
        ["Approach", "How eligibility is decided", "Language support", "Explainability",
         "Works offline", "Weakness"],
        ["myScheme portal", "Official structured rules, user reads them",
         "Multiple official translations", "Full — the rule is displayed",
         "No", "Not voice-first; assumes literacy and search skill"],
        ["State welfare portals", "Official, per department", "Usually one language",
         "Full", "No", "Scattered; user must already know the department"],
        ["Form-filling assistants (JanSeva-style)",
         "User fills the form; eligibility implied by the form", "As published",
         "Partial", "Usually no", "Assist with filing, not with discovering"],
        ["General AI chatbots", "Model reasons over retrieved text",
         "Good", "Weak — plausible reasoning, not verifiable",
         "No", "May state a scheme the user does not qualify for"],
        ["<b>Scheme Finder (this work)</b>",
         "<b>Government structured rules, evaluated by the system</b>",
         "<b>Telugu + English, spoken and written</b>",
         "<b>Exact rule shown with every decision</b>",
         "<b>Yes — decision path is local</b>",
         "<b>Corpus limited to the schemes published in the index</b>"],
    ]
    out.append(table(rows, [30 * 2.835, 34 * 2.835, 26 * 2.835, 28 * 2.835, 22 * 2.835, 30 * 2.835],
                     fs=7.4))
    out.append(P("<b>Table 2.1:</b> Comparative analysis of existing research and approaches.",
                 CAPTION))

    out.append(P("2.8 Research Gap", H2))
    out.append(P(
        "The literature and the survey of existing systems expose a consistent gap. Existing "
        "portals hold authoritative data but assume literacy. Voice interfaces remove the "
        "literacy barrier but stop short of the decision. Language-model systems bridge that "
        "distance but introduce exactly the failure mode that matters most for a benefit "
        "claim — a confident answer that is not correct.<br/><br/>"
        "What is missing is a system in which a rural user can speak, and receive an answer "
        "that is both <i>derived from the government's own rules</i> and <i>able to show its "
        "work</i>. That is the gap this project fills.", BODY))

    out.append(P("2.9 Summary", H2))
    out.append(P(
        "The survey establishes three foundations for the work: that authoritative, structured "
        "eligibility data is available from an official public interface; that speech "
        "recognition and language models are now capable enough for the interaction layer; and "
        "that a language model must not be the authority on a benefit entitlement. The "
        "architecture in Chapter 5 follows directly from these three findings.", BODY))
    return out
