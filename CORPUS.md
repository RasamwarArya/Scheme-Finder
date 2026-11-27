# Scheme corpus — schema and provenance

**File:** `data/schemes.json` · 18 records · ~251 KB
**Builder:** `scripts/fetch_schemes.py` (re-runnable; same output from the same source)
**Last built:** 2026-11-27

## Provenance — every fact is the government's own

| Source | Endpoint | Gives |
|---|---|---|
| myScheme detail (official domain, API Setu-backed) | `https://www.myscheme.gov.in/api/apisetu/schemes?slug=<slug>&lang=<en\|te>` | benefits, eligibility text, exclusions, application steps |
| myScheme documents | `https://www.myscheme.gov.in/api/apisetu/schemes/<schemeId>/documents?lang=<en\|te>` | required documents |
| myScheme search index | `https://www.myscheme.gov.in/api/apisetu/search/schemes/facets?lang=en&q=<filters>` | **structured** eligibility: age bounds per gender/caste, beneficiary state, level, scheme-for |

No API key, no login, no scraping of any private endpoint. `robots.txt` allows `/`.
Every record carries `source_url` (the public myScheme page) and `verified_on` (fetch date).

## Record fields (43 per record)

### Identity
| Field | Meaning |
|---|---|
| `id` | myScheme slug (stable key) |
| `scheme_id` | myScheme internal id |
| `name_en`, `name_te` | official names in both languages |
| `short_title` | acronym (PM-KISAN, KLP) |
| `level` | `central` / `state` |
| `ministry`, `department` | nodal ministry / department |
| `category`, `sub_category`, `tags` | government classification |
| `scheme_for` | `Family` / `Individual` |
| `open_date`, `dbt`, `close_date` | dates and DBT flag |

### Verified text — English + Telugu
`brief_en/te`, `objective_en/te`, `benefits_en/te`, `eligibility_en/te` (list),
`exclusions_en/te` (list), `definitions_en` (list), `documents_en/te` (list),
`application_steps_en/te` (list), `references` (official guideline PDFs/forms).

`benefit_summary_en/te` = `benefits_*` when the source publishes a benefits block,
otherwise the source's own brief text. Always verbatim source wording.

### `rules` — machine-readable eligibility (from the government index)
```json
"rules": {
  "level": "State",
  "beneficiary_states": ["Telangana"],
  "scheme_for": "Family",
  "age_bounds": {
    "female": {"gte": 18, "lte": 35},
    "male":   {"gte": 18, "lte": 35},
    "sc":     {"gte": 18, "lte": 35},
    ...
  },
  "close_date": null,
  "priority": null
}
```
`age_bounds` keys: `female`, `male`, `general`, `obc`, `sc`, `st`, `ews`, `widowed`,
`person with disability`, `de-notified...`, `particularly vulnerable tribal groups (pvtg)`.

### Completeness flags
`has_benefits`, `has_eligibility`, `has_documents`, `has_telugu`, `has_rules`, `complete`.
A record with `complete: false` is not fit to show a user — it is missing source data.

## Current corpus (18)

**Telangana (12):** Kalyana Lakshmi Pathakam · Shaadi Mubarak · Maternity Benefit ·
Relief to Unregistered Workers · Hospitalisation Relief · Disability Relief ·
Rythu Bima · ₹5 Lakh Insurance Cover to Farmers · Dalit Bandhu · Haritha Haram ·
KCR Nutrition Kit · Marriage Gift

**Central, applicable in Telangana (6):** PM-KISAN · PM Surya Ghar · MGNREGA ·
PMAY Urban 2.0 · PM Ujjwala 2.0 · SMILE (Composite Medical Health)

## Known source gaps (verified, not workarounds)

1. **`ab-pmjay` (Ayushman Bharat PM-JAY)** — present in the search index with full age
   bounds, but its detail document returns `data: []`, so no benefits/eligibility text
   can be fetched. Excluded deliberately rather than half-filled.
2. **`dalit-bandhu`, `haritha-haram`** — the source publishes no `benefits_md` block;
   their benefit statements live in the objective/brief text, so `benefit_summary_*`
   falls back to that verbatim text.
3. **Gruha Jyothi and Rythu Bharosa are no longer in the index.** Telangana renamed
   or replaced them after the 2023 government change — `Haritha Haram` now carries the
   farm-input-support role. Do not hard-code the old names.
4. **`ioap` / `ioap-u` (INDIRAMMA Old Age Pension) are Andhra Pradesh schemes**, not
   Telangana. They were removed from the corpus. The Telangana old-age pension
   (Aasara / Indiramma Indlu) is not on myScheme — it needs the state portal as a
   second source if we want it.

## API behaviour worth remembering

- `page=` is **ignored**; the offset parameter is `from=`.
- Only `beneficiaryState`, `level` and the separate `keyword` param are honoured.
  `slug`, `id`, `schemeName` filters are silently ignored and return the default page.
- Full index: **5,204 schemes**; central: 744; Telangana: 23.
- `lang=te` returns the full Telugu translation of every field.
- Telugu in the source is machine-translated and imperfect — e.g. PM-KISAN's benefit
  renders as *"ఆలయ నిర్మాణానికి"* (temple construction) for "₹6000 per annum per family".
  This is the gap the LLM phrasing layer exists to smooth — without changing the facts.
