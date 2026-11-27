# AI Scheme Finder for Rural and Low-Literacy Users

A voice-first assistant that helps rural and low-literacy users in Telangana discover
the Indian government welfare schemes they qualify for, explains them in plain
Telugu or English, and lists the documents they need and where to apply.

**Capstone project — K L University Hyderabad, Department of Computer Science and Engineering.**

| | |
|---|---|
| Live website | https://rasamwararya.github.io/Scheme-Finder/ |
| Repository | https://github.com/RasamwarArya/Scheme-Finder |
| Scheme data | myScheme.gov.in public API (API Setu) — 18 schemes, English + Telugu |
| AI | NVIDIA NIM (free tier) — profile extraction and explanation only |
| Eligibility | deterministic rules from the government's own structured index |

---

## The idea in one line

A person speaks one sentence — *"నేను 45 సంవత్సరాలు, వరంగల్‌లో రైతను, 2 ఎకరాలు భూమి ఉంది"* — and the
system replies with the schemes they qualify for, why, what documents to take, and
where to apply.

## Why the AI is kept out of the decision

The single most important design decision in this project: **the LLM never decides
eligibility.**

The government already publishes eligibility rules in a machine-readable form. We
read them directly from the myScheme search index, where each scheme carries age
bounds per demographic group, the beneficiary state, and whether the scheme is for a
family or an individual. The rule engine evaluates those fields against the person's
profile and nothing else.

The LLM is used for two jobs only:

1. **Understanding** — turning a spoken sentence into a structured profile.
2. **Phrasing** — rewriting verified government facts into easier language.

This was not a stylistic preference. Measured against seven NVIDIA NIM models on the
same Telugu task, the fast model (0.9 s, usable for voice) rewrote *"₹6,000 per year
in three instalments"* as *"₹6,000 three times"* — a 3× overstatement of a government
benefit — while the accurate model took 27 seconds, which is unusable in a
conversation. Keeping the facts out of the model's hands solves both problems at once.

The engine also distinguishes **UNKNOWN** from **INELIGIBLE**. A rural user who has
not answered enough questions is never told "you do not qualify" — that is a false
negative with real consequences.

## How it works

```
  voice / text
        │
        ▼
  ┌──────────────────┐   free text  →  structured profile
  │  faster-whisper  │   (NVIDIA NIM, fast model, ~1 s)
  │  + NVIDIA NIM    │
  └────────┬─────────┘
           ▼
     profile { age, gender, state, caste, occupation, land, income }
           │
           ▼
  ┌──────────────────┐   government structured index
  │  RULE ENGINE     │   → MATCH / UNKNOWN / INELIGIBLE + reasons
  │  (no LLM)        │
  └────────┬─────────┘
           ▼
  ┌──────────────────┐   verified facts re-worded (NVIDIA NIM, quality model)
  │  explanation +   │   + gTTS speech output
  │  gTTS voice      │
  └──────────────────┘
```

## Layout

```
Scheme-Finder/
├── core/
│   ├── corpus.py        loads the verified scheme corpus
│   ├── eligibility.py   THE RULE ENGINE — no LLM, no network, fully tested
│   ├── llm.py           NVIDIA NIM client (profile extraction + explanation)
│   └── speech.py        faster-whisper STT + gTTS TTS
├── api/
│   └── main.py          FastAPI — serves the website and the API
├── ui/
│   └── app.py           Streamlit demo UI
├── web/                 the public website (static, also deployed to GitHub Pages)
│   ├── index.html
│   ├── styles.css
│   ├── app.js           JavaScript mirror of the rule engine
│   └── data/schemes.json
├── data/
│   └── schemes.json     the verified corpus (18 schemes, en + te)
├── scripts/
│   ├── fetch_schemes.py      rebuild the corpus from the live government API
│   └── build_web_snapshot.py rebuild the static-site snapshot
├── tests/
│   ├── test_eligibility.py   44 tests over the rule engine
│   ├── test_parity.py        browser engine vs API — 216 decisions compared
│   └── parity_runner.js      loads web/app.js under Node for the parity test
├── docs/                final report and screenshots
├── CORPUS.md            corpus schema, provenance and known gaps
├── requirements.txt
└── run.bat              one-click launcher
```

## Run it

```bat
run.bat
```
opens **http://127.0.0.1:8000**.

Manually:

```bash
python -m pip install -r requirements.txt
python scripts/fetch_schemes.py          # refresh the corpus from the live API
python scripts/build_web_snapshot.py     # refresh the website snapshot
python -m uvicorn api.main:app --port 8000
```

The Streamlit demo (for the viva):

```bash
python -m streamlit run ui/app.py --server.port 8501
```

### The NVIDIA NIM key

The AI features need a free NVIDIA NIM key from <https://build.nvidia.com>. Put it in
`secure/.env` (git-ignored, never committed):

```
NVIDIA_NIM_API_KEY=nvapi-...
NVIDIA_NIM_BASE_URL=https://integrate.api.nvidia.com/v1
```

Without a key the site still works completely: the rule engine and the government
text run entirely in the browser, and only the profile extraction and the
re-phrasing are unavailable.

## Tests

```bash
python tests/test_eligibility.py   # 44 assertions over the rule engine
python tests/test_parity.py        # 216 decisions: browser engine vs API
```

The first suite covers the corpus integrity, the state rule, the age rule, demographic
restrictions, the scheme-for rule, the gender requirement carried in the official
eligibility text, the UNKNOWN-vs-INELIGIBLE distinction, ranking, and a purity check
that the rule engine contains no LLM or network dependency at all.

The second suite loads the real `web/app.js` under Node and compares its verdict for
every scheme against the Python engine, over 12 profiles — including profiles with
almost nothing filled in. The website ships as a static build with its own copy of the
rules, so this test is what stops the public site and the API from disagreeing.

## Where the data comes from

Everything scheme-related comes from the Government of India, through the public
myScheme API Setu endpoint on the official domain:

```
https://www.myscheme.gov.in/api/apisetu/schemes?slug=<slug>&lang=<en|te>
https://www.myscheme.gov.in/api/apisetu/search/schemes/facets?lang=en&q=<filters>
```

No API key, no login, no scraping of any private endpoint. Every record in
`data/schemes.json` carries the public myScheme page it came from and the date it
was fetched. See `CORPUS.md` for the full schema, the API quirks, and the known gaps
in the source data.

## Honest limitations

- The structured index exposes **age, state and family/individual**. Other criteria
  (occupation, disability, widowhood, land ceiling) appear only in the official
  eligibility *text*, which the system shows to the user but cannot always evaluate
  mechanically. They are listed as limitations in the final report.
- The Telugu in the source is machine-translated and imperfect — the official Telugu
  for PM-KISAN's benefit renders as *"ఆలయ నిర్మాణానికి"* (temple construction) for
  "₹6000 per annum per family". The LLM phrasing layer exists to smooth this, without
  touching the facts.
- The Telangana old-age pension (Aasara / Indiramma Indlu) is not on myScheme and is
  therefore not in the corpus.
- **This is a learning project, not a government service.** Always confirm on the
  official portal before applying.

## Team

Srivalli (2310030358) · G V K N Chaitanya (2310030253) · R. Arya (2310030100) ·
M B Ram Mohan Rao (2310030261)
Guide: Dr. B. Uma Rani, Associate Professor, CSE, K L University Hyderabad
