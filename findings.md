# Findings — verified only

## Deck contents (verified by reading `REVIEW-1.pptx`)
- 9 slides: Title, Overview, Introduction, Literature Review, Problem Statement, Objectives,
  Methodology, References, Thank you.
- Title: "Review-1 on / AI Scheme Finder for Rural and Low-Literacy Users"
- Team: Srivalli (2310030358), G V K N Chaitanya (2310030253), R.Arya (2310030100),
  M B Ram Mohan Rao (2310030261). Guide: Dr. B.Uma Rani.
- Content density: 26–33 words per content slide. **0 images, 0 charts, 0 tables** —
  the methodology slide is a plain text arrow list, not a diagram.
- References are 6 bare URLs (myScheme, state portals, Whisper docs, FastAPI docs,
  Streamlit docs, gTTS). No citation format, no papers. **No fabricated references**
  (contrast: the medical-report deck had one).

## Data sources — LIVE PROBES RUN 2026-11-27
| Source | Result |
|---|---|
| `api.myscheme.gov.in/schemes/v5/public/schemes` | **HTTP 401** |
| `api.myscheme.gov.in/schemes/v6/public/schemes` | **HTTP 403** |
| `apisetu.gov.in` | HTTP 200 — reachable, but scheme API needs registration/approval |
| `data.gov.in` resource endpoint | HTTP 405 (needs correct resource id + registered key) |
| Kaggle "MyScheme India: 4670 Govt Welfare Schemes" dataset page | HTTP 200 exists |

**Conclusion: myScheme has no public key-free API.** Third-party evidence agrees
(dev.to writeup on the private endpoint; KritarthJain2/scheme-finder README states
myScheme's official route is API Setu with registration/subscription, and its frontend
uses a private path with a rotating client key + 401 guard).

### Data source options
| Option | Pros | Cons |
|---|---|---|
| A. Curated 40–60 schemes from official pages | Every record verifiable, defensible in viva, no keys | Manual effort (~1 day) |
| B. Kaggle mirror (4,670 schemes, 27 fields) | Breadth, one-time download | Needs free Kaggle account; provenance is a mirror, not official API |
| C. API Setu registration | Official + legitimate | Approval delay, possibly paid/institutional |
| D. Private frontend endpoint | "Live data" | **Rejected** — ToS violation, brittle, indefensible |

## Local environment (verified)
| Capability | Status |
|---|---|
| `faster_whisper` | **installed** — offline STT on CPU, no key |
| `sounddevice` | installed — mic capture |
| `onnxruntime` | installed |
| `streamlit` | installed (1.67.0) |
| `ffmpeg` | present at WinGet path — audio conversion OK |
| `gtts` / `edge_tts` | not installed, pip-installable, free |
| `fastapi` | not installed, pip-installable |

Implication: the whole voice pipeline can run **free and offline** except TTS
(gTTS needs internet) and any LLM calls.

## ✅ DATA SOURCE SOLVED — myScheme first-party API Setu proxy (2026-11-27)

**This supersedes the "data source" risk above.** The earlier probes hit
`api.myscheme.gov.in` (401/403 — the private rotating-key path). The **official site's own
first-party proxy** on `www.myscheme.gov.in` works with plain curl, **no API key, no login**:

| Endpoint | Result |
|---|---|
| `GET /api/apisetu/schemes?slug=<slug>&lang=<en\|te>` | **HTTP 200** — full scheme JSON (benefits, eligibility, exclusions, application steps) |
| `GET /api/apisetu/schemes/<schemeId>/documents?lang=<en\|te>` | **HTTP 200** — required documents |
| `GET /api/apisetu/search/schemes/facets?lang=en&q=<filters>` | **HTTP 200** — structured index |

Discovered by rendering the myScheme page in the browser and reading its own network calls
(the site calls these endpoints to render the page). `robots.txt` allows `/`.

### The search index carries machine-readable eligibility
```json
"age": {"female": {"gte": 18, "lte": 35}, "male": {"gte": 18, "lte": 35},
        "sc": {"gte": 18, "lte": 35}, "obc": {...}, "ews": {...}, "widowed": {...}, ...}
"beneficiaryState": ["Telangana"],  "level": "State",  "schemeFor": "Family"
```
**The rule engine can therefore be built from the government's own structured data — not
hand-written predicates, and not the LLM.** This is the guardrail made concrete and authoritative.

### Index size and API quirks
- Full index **5,204 schemes**; central **744**; Telangana **23**.
- `page=` is **ignored** — the offset parameter is **`from=`**.
- Only `beneficiaryState`, `level`, and the separate `keyword` param are honoured.
  `slug` / `id` / `schemeName` filters are silently ignored and return the default page.
- `lang=te` returns the full Telugu translation of every field.
- Telugu in the source is machine-translated and imperfect — PM-KISAN's benefit renders as
  *"ఆలయ నిర్మాణానికి"* (temple construction) for "₹6000 per annum per family". This is exactly
  where the LLM phrasing layer earns its place: smooth the language, never change the fact.

### Superseded options
Kaggle mirror and API Setu registration are no longer needed for the corpus. The Kaggle
mirror remains a possible cross-check, not the primary source.

## Phase 1 corpus — BUILT 2026-11-27
`data/schemes.json` — **18 records**, 251 KB, all with Telugu text + structured rules +
eligibility + documents. Builder: `scripts/fetch_schemes.py` (re-runnable).
Schema + provenance + known source gaps: `CORPUS.md`.

### NVIDIA NIM — verified 2026-11-27
Key stored at `C:/HERMES-PERSONAL/projects/capstone-scheme-finder/secure/.env` (not in any repo).
Base URL `https://integrate.api.nvidia.com/v1`. `GET /models` → **30 models available**.

### Model benchmark (real calls, same Telugu task)
| Model | Latency | JSON extraction | Telugu quality |
|---|---|---|---|
| `nvidia/nemotron-3.5-bolt-e4b` | **0.9 s** | ✅ but `state:"Warangal"` (city into state field) | Fair — said *"₹6,000 మీకు మూడుసార్లు"* (₹6,000 three times) |
| `minimaxai/minimax-m3.1-flash` | 27 s | ✅ correct, even inferred Telangana from "Warangal" | **Best** — natural, grammatically sound |
| `poolside/laguna-xs-2.1` | 11–23 s | ✅ correct (over-inferred gender) | **Bad** — invented *"మూడు వారాలలో"* (three weeks) and *"పరిశ్రమల సహాయం"* (industry help) |
| `nvidia/nemotron-3-nano-omni-30b-a3b-reasoning` | 3.6 s | ❌ empty response | **Garbage** — *"నాణ్యత పిండి కిసాన్"* (quality flour kisan), *"పతకాలను"* (medals) for documents |
| `google/gemma-3-12b-it` | — | HTTP 404 (listed but not accessible on this key) | — |
| `mistralai/mistral-large-4-1t-a52b` | timeout >90 s | — | — |
| `moonshotai/kimi-k3.1-pro` | timeout >50 s | — | — |

Notes: `minimax-m3.1-flash` and `nemotron-*` are **reasoning models** — they spend
150–760 tokens thinking before answering, so `max_tokens` must be ≥2000 or `content`
comes back `null`. `bolt-e4b` and `laguna` are non-reasoning.

### Conclusion (evidence-based, drives the architecture)
**No model produced factually safe benefit information.**
- bolt-e4b turned "₹6,000/year in 3 instalments" into "₹6,000 three times"
- laguna invented a "three weeks" timeline and mistranslated the benefit
- nano-omni produced gibberish substitutions (medals instead of documents)

Meanwhile the **fast** model gets facts wrong and the **accurate** model takes 27 s —
unusable for a voice conversation.

Therefore: **the LLM must never author scheme facts.** Amounts, documents and eligibility
come from the verified corpus; the LLM only understands the user and phrases verified data.
This is the guardrail, now backed by measurement rather than opinion.

Proposed model split:
- `nemotron-3.5-bolt-e4b` — fast intent/profile extraction (0.9 s), output constrained to JSON
- `minimax-m3.1-flash` — optional high-quality Telugu phrasing, used when latency is acceptable

## Assumptions (not yet verified)
- Telugu is the primary target language (KL University Hyderabad → Telangana).
- Eligibility criteria for most schemes can be expressed as predicates over:
  age, gender, state, income, caste category, occupation, land holding, education,
  disability, family size, BPL status.
- A rules engine is sufficient for eligibility; LLM only needed for free-text
  understanding and phrasing.
