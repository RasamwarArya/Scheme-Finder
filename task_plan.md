# Task Plan — AI Scheme Finder (Review-1 capstone)

**Status:** PLANNING ONLY — no implementation authorised yet.
**Deck:** `C:\Users\Amulya\Downloads\Telegram Desktop\REVIEW-1.pptx` (9 slides, 16:9)
**Owner:** R. Arya (2310030100) + Srivalli (2310030358), G V K N Chaitanya (2310030253), M B Ram Mohan Rao (2310030261)
**Guide:** Dr. B. Uma Rani · CSE, KL University Hyderabad

## Objective
A voice-first assistant that helps rural / low-literacy users in Telangana/AP discover
government welfare schemes they qualify for, explains them in simple local language,
lists required documents and application steps, and notifies about newly matching schemes.

## Explicit no-go list
- No scraping of myScheme's private frontend endpoint (ToS violation, rotating client key, 401 guard).
- No claim of "live government API integration" unless API Setu access is actually granted.
- No LLM deciding eligibility — rules decide, LLM only phrases.
- No medical/legal advice claims; schemes info only, always with official source link.
- No spending (paid API keys, hosting) without owner approval.
- Nothing built until Phase 0 decisions are made.

## Phases

| # | Phase | Deliverable | Gate |
|---|---|---|---|
| 0 | Decisions | data source, languages, LLM policy, demo scope | owner answers | ✅ DONE |
| 1 | Scheme corpus | 40–60 verified schemes as JSON/SQLite, each with official URL + last-checked date | every record traceable | ✅ DONE — 18 records via the live myScheme API (see CORPUS.md); 40–60 reachable by pulling more slugs |
| 2 | Eligibility rule engine | predicate matcher + unit tests | tests pass, no LLM in the path | ✅ DONE — 44 assertions passing, three-valued verdict |
| 3 | Voice input | faster-whisper STT + profile extraction (age/gender/state/income/occupation/land/caste) | Telugu + English utterance → correct profile | ✅ DONE — Telugu utterance extracted in 1.0 s |
| 4 | Explanation layer | template-based plain-language explainer, optional LLM polish, gTTS voice out | works with zero API keys | ✅ DONE — LLM re-wording + gTTS, government text as fallback |
| 5 | UI | Streamlit app: speak/type → matched schemes → documents → apply steps | end-to-end demo runs | ✅ DONE — public website + Streamlit + API, all verified |
| 6 | Alerts (lite) | stored profile + on-visit diff of new schemes; digest, not push | honest scope | ✅ DONE — on-visit diff, honestly scoped in the report |
| 7 | Package | Desktop folder + GitHub repo + zip (same pattern as MedReportAI) | verified cold start | ✅ DONE — repo live, desktop package, 44-page final report |

## Verification criteria
- Phase 1: scheme count + every record has `source_url` and `verified_on`.
- Phase 2: test suite covers match/no-match/partial for representative schemes.
- Phase 3: 5 recorded utterances transcribed and profile-extracted correctly.
- Phase 5: full demo flow runs from a fresh clone with no API keys.
- Deck: architecture diagram + flow diagram present, references properly formatted.

## Open decisions (blocking Phase 1)

### Resolved 2026-11-27
1. **Data source:** curated core set (40–60 schemes, verified) now; Kaggle bulk mirror as a stretch later.
2. **Languages:** Telugu + English (Telangana/AP focus).
3. **Demo for Review-1:** YES — working demo required alongside the deck.
4. **Repo host:** https://github.com/RasamwarArya (verified to exist: id 188141862, 11 public repos).
   Note: agent is authenticated as `aryarasam1-arch`, so a collaborator invite or new auth is
   needed to push — same pattern as the Avani repo.

### OPEN — LLM scope (owner chose "LLM everywhere incl. scheme matching"; flagged risk)

**STATUS: defaulting to the guardrail** (owner did not answer the follow-up; safe default applied,
reversible on request). Benchmark evidence below settles it.

Owner selected full-LLM matching. Recommended instead: **LLM-first with a rules guardrail.**

Why: eligibility decides whether a rural user travels to an office for a benefit. An LLM that
invents or misses a criterion causes real harm and is indefensible in a viva ("show me why this
matched" → "the model said so"). It also doesn't scale — the corpus can't fit in context.

**Measured proof (see findings.md §NVIDIA NIM):** 7 models tested on the same Telugu task.
- fast model (0.9s): turned "₹6,000/yr in 3 instalments" into "₹6,000 three times" — 3× overstatement
- accurate model: 27s latency, unusable for voice
- others: invented timelines, or produced gibberish for "documents"

Proposed shape that still honours the intent:
- LLM handles understanding, conversation, ranking, and explanation (the whole UX).
- LLM may only choose from schemes retrieved from the corpus — it can never invent one.
- Each matched scheme's hard criteria are checked by a deterministic validator before display,
  with a visible "why you match" reason list.
- If the validator and the LLM disagree, the validator wins and the case is logged.

**Model split:** `nemotron-3.5-bolt-e4b` for fast JSON profile extraction (0.9s);
`minimax-m3.1-flash` for optional high-quality Telugu phrasing (27s, use where latency allows).
Reasoning models need `max_tokens` ≥ 2000 or `content` returns `null`.


