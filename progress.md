# Progress log

## 2026-11-27 — planning session
- Read `REVIEW-1.pptx` (9 slides). Extracted team, guide, section flow, density stats.
- Probed myScheme API: v5 → 401, v6 → 403. Confirmed no public key-free API.
- Checked data.gov.in (405), apisetu.gov.in (200), Kaggle dataset page (200).
- Audited local environment: faster_whisper YES, sounddevice YES, streamlit YES,
  ffmpeg present, gtts/edge_tts/fastapi missing but installable.
- Wrote `task_plan.md` and `findings.md`.
- Owner decisions: curated corpus first + Kaggle stretch; Telugu + English; working demo
  required; repo at github.com/RasamwarArya.
- NVIDIA NIM key received and stored at `secure/.env` (gitignored, never committed).
  Verified live: 30 models. Benchmarked 7 models on the same Telugu task; wrote results
  to `findings.md`. Discovered reasoning models return `null` content under ~2000 max_tokens.
- Follow-up question on the LLM guardrail went unanswered (timed out) → defaulted to the
  guardrail, documented as reversible.
- No product code written. No repo created. Nothing outside this project folder changed.

## 2026-11-27 — Phase 1 (corpus) built
- **Data source solved.** The official myScheme site calls its own first-party API Setu proxy
  at `www.myscheme.gov.in/api/apisetu/...` — plain curl, no key, no login, robots allows it.
  Found by rendering a myScheme page in the browser and reading its network calls. The earlier
  401/403 probes were against a different, private host.
- The search index returns **structured eligibility** (age bounds per gender/caste, state,
  level, scheme-for). The rule engine can be built from the government's own data.
- `lang=te` returns full Telugu for every field.
- Wrote `scripts/fetch_schemes.py` (re-runnable builder) and produced `data/schemes.json`:
  **18 records**, 251 KB — 18/18 with Telugu, rules, eligibility and documents; 16/18 with a
  dedicated benefits block (2 fall back to the source's brief text).
- Corpus: 12 Telangana + 6 central schemes applicable in Telangana. Every record carries
  `source_url` + `verified_on`.
- Fixed along the way: `page=` is ignored (offset param is `from=`); `slug`/`id`/`schemeName`
  filters are silently ignored; entity escaping is up to 3 levels deep; `<br>` and stray
  `1.` list markers leaked into text.
- Corrected two wrong picks: `ioap`/`ioap-u` (INDIRAMMA Old Age Pension) are **Andhra Pradesh**
  schemes, not Telangana — replaced with `rttuw`, `hrs`, `dr-tbocwwb`. `mjpjay` is Maharashtra's
  health scheme, not Ayushman Bharat — correct slug is `ab-pmjay`, whose detail document is
  empty at the source, so it is excluded rather than half-filled.
- Noted: **Gruha Jyothi and Rythu Bharosa are no longer in the index** (renamed/replaced after
  the 2023 Telangana government change; `Haritha Haram` now carries the farm-input role).
- Wrote `CORPUS.md` — schema, provenance, API quirks, known source gaps.

## 2026-11-27 — Phase 2 (rule engine) built
- `core/eligibility.py`: four checks (state, age, scheme-for, demographic restriction) and a
  three-valued verdict — MATCH / UNKNOWN / INELIGIBLE — each with an English and a Telugu reason.
- Two rules derived from the source rather than invented: a scheme with **no general age band**
  is restricted to the groups it names (PM Ujjwala 2.0 lists only `female`, Dalit Bandhu only
  `sc`); and an explicit gender requirement in the official eligibility **text**
  ("should be a woman", "(Women only)", "unmarried girl") is applied and quoted.
- `tests/test_eligibility.py`: **44 assertions, all passing**, including a structural check that
  the decision path contains no model, network or HTTP reference.

## 2026-11-27 — Phases 3-5 (voice, explanation, website) built
- `core/llm.py`: NVIDIA NIM client. Fast model `nemotron-3.5-bolt-e4b` for profile extraction
  (measured 1.0 s), quality model `minimax-m3.1-flash` for re-wording.
- `core/speech.py`: faster-whisper STT (local, offline) + gTTS TTS. Both verified working.
- `api/main.py`: FastAPI — 8 endpoints, serves the website. `/api/health` green.
- `web/`: public static website — one big microphone button, four worked examples, editable
  profile, result cards with the reason for each decision, Telugu/English toggle, 390 px layout.
  `web/app.js` mirrors the rule engine so the static build works with no backend.
- `ui/app.py`: Streamlit demo interface.
- Bugs found by testing and fixed: the JS engine returned "eligible" for everything when age
  was unknown (Python correctly returns unknown); the model inferred `family_type: Individual`
  and wrongly excluded family schemes; the website did not use the live API when served by it;
  the local age parser missed "I am 45".

## 2026-11-27 — deployment
- Pushed to `github.com/RasamwarArya/Scheme-Finder` (public). `gh-pages` branch carries the site.
- **GitHub Pages could not be enabled**: it needs repository admin, and the collaborator grant
  gives push only. The Actions workflow also fails with "Resource not accessible by integration"
  because the Pages site does not exist. One manual click in the repository settings is required.
- **Live public URL in the meantime:** a Cloudflare quick tunnel, supervised by
  `scripts/keep_tunnel_alive.py`, which writes the current address to `LIVE_URL.txt`. Verified
  reachable from an external network.

## 2026-11-27 — Phase 7 (packaging and report)
- Figures generated: architecture, methodology flow, model benchmark, corpus composition,
  test distribution.
- Screenshots captured: home, results, Telugu, mobile.
- **Final report built**: `docs/Scheme_Finder_Final_Report.pdf`, 44 pages, 1.5 MB, mirroring the
  X-LearnNet KLH report structure (certificate, abstract, acknowledgement, TOC, lists of tables
  and figures, 8 chapters, references, 3 appendices).
- Fixed during report QA: the rupee sign rendered as a black box (base-14 fonts lack U+20B9)
  and Telugu runs were not being routed to the Telugu-capable font. Both now render correctly.
- Desktop package and zip produced alongside the earlier medical-report deliverables.

## 2026-11-28 — Phase 8 (bug found by the owner, fixed)
The owner reported the site returned no answer for *"any schemes for students who want to go
for startups"*. Four real defects, all now fixed and covered by tests:

1. **`web/app.js` crashed on a sparse profile.** `reasons` was declared `const` but the
   "not enough information yet" branch reassigned it, so every scheme threw
   `Assignment to constant variable`, `matchAll()` aborted and the page rendered nothing.
   This only fired when the profile had no age or state, which is why the earlier demo
   inputs never hit it.
2. **The browser engine disagreed with the Python engine.** JavaScript stopped at the
   first failing rule; Python listed every failing rule. The two also differed on
   `family_type_stated`, so an inferred "Individual" could rule a family scheme out in
   the browser but not in the API. `web/app.js` `evaluate()` was rewritten to mirror
   `core/eligibility.py` exactly, and `tests/test_parity.py` now loads the real
   `web/app.js` under Node and compares **216 scheme decisions across 12 profiles** —
   all agree.
3. **The site said "add a few more details" without saying which.** It now names the
   missing fields as one-tap chips that open the edit panel and focus the right input,
   and highlights them in the profile grid.
4. **Three profile labels showed their raw i18n keys** (`LAND_ACRES`, `ANNUAL_INCOME`,
   `FAMILY_TYPE`) because the label keys did not match the translation table. Fixed.

Tests: 44 Python assertions + 216 parity decisions, all passing. Report rebuilt with the
parity suite documented in Chapters 1 and 7.

### Next action
Owner enables GitHub Pages (Settings -> Pages -> Source: `gh-pages` / `/root`) to give the
project a permanent public URL.

