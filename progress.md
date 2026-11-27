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

### Next action
Phase 2: the eligibility rule engine, built on the corpus's `rules.age_bounds` +
`rules.beneficiary_states`, with unit tests. No LLM in the matching path.

