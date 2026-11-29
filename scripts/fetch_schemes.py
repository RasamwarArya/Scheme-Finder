"""Phase 1 — build the verified scheme corpus.

Source: myScheme public API Setu endpoint on the official government domain.
    https://www.myscheme.gov.in/api/apisetu/schemes?slug=<slug>&lang=<en|te>
    https://www.myscheme.gov.in/api/apisetu/schemes/<schemeId>/documents?lang=<en|te>

Facts (benefits, eligibility, exclusions, documents, application steps) come verbatim
from the government source in English AND Telugu. Nothing is inferred or written by an
LLM here — the corpus only carries what the source published, plus the source URL and
the date it was fetched.

Usage:  python scripts/fetch_schemes.py [--slugs a,b,c]
Output: data/schemes.json
"""
from __future__ import annotations

import argparse
import html
import json
import re
import sys
import time
import urllib.error
import urllib.request
from datetime import date
from pathlib import Path
from scheme_overrides import SCHEME_OVERRIDES, VERIFIED_AGE_BOUNDS

BASE = "https://www.myscheme.gov.in/api/apisetu"
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "schemes.json"

# Phase-1 core: Telangana schemes a rural user actually meets, plus the central
# schemes that apply in Telangana. Slugs taken from the live myScheme index.
CORE_SLUGS = [
    # --- Telangana ---
    "klp",                 # Kalyana Lakshmi Pathakam
    "sms",                 # Shaadi Mubarak Scheme
    "mbs-t",               # Maternity Benefit Scheme - Telangana
    "rttuw",               # Relief to the Unregistered Workers
    "hrs",                 # Hospitalisation Relief Scheme
    "dr-tbocwwb",          # Disability Relief - Telangana
    "rythu-bima",          # Rythu Bima Scheme
    "farmer-insurance",    # Rs 5 Lakh Insurance Cover To Farmers
    "dalit-bandhu",        # Dalit Bandhu
    "haritha-haram",       # Haritha Haram
    "kcr-nutrition-kit",   # KCR Nutrition Kit
    "mgs-tbocwwb",         # Marriage Gift Scheme - Telangana
    # --- Central, applicable in Telangana ---
    "pm-kisan",            # PM-KISAN
    "pmsgmb",              # PM Surya Ghar: Muft Bijli Yojana
    "mgnrega",             # MGNREGA
    "pmay-u",              # PMAY Urban 2.0
    "pmuy2",               # PM Ujjwala 2.0
    "cmhtp-crwtp-smile",   # Support for Marginalized Individuals for Livelihoods
    # NOTE: "ab-pmjay" (Ayushman Bharat PM-JAY) is listed in the search index but its
    # detail document is empty at the source, so it cannot be fetched. Left out on purpose.
]

UA = "Mozilla/5.0 (compatible; SchemeFinderCapstone/1.0; educational project)"


def fetch(url: str, timeout: int = 40) -> dict | None:
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            payload = json.load(r)
    except urllib.error.HTTPError as e:
        print(f"    HTTP {e.code} {url}", file=sys.stderr)
        return None
    except Exception as e:
        print(f"    ERR {type(e).__name__}: {e}", file=sys.stderr)
        return None
    if payload.get("statusCode") not in (200, "200"):
        print(f"    status={payload.get('statusCode')} {url}", file=sys.stderr)
        return None
    return payload


def clean_md(s: str | None) -> str:
    """Turn the source markdown into plain text."""
    if not s:
        return ""
    # the source escapes entities to varying depth (up to 3 levels in pmsgmb)
    for _ in range(4):
        nxt = html.unescape(s)
        if nxt == s:
            break
        s = nxt
    s = re.sub(r"<br\s*/?>", "\n", s, flags=re.I)          # <br> -> newline
    s = re.sub(r"</?p[^>]*>", "\n", s, flags=re.I)          # stray paragraph tags
    s = re.sub(r"<[^>]+>", "", s)                           # any other markup
    s = re.sub(r"^\s*#{1,6}\s*", "", s, flags=re.M)      # headings
    s = re.sub(r"\*\*(.+?)\*\*", r"\1", s, flags=re.S)   # bold
    s = re.sub(r"(?<!\*)\*(?!\*)", "", s)               # italics
    s = re.sub(r"\[\s*\]\((.*?)\)", r"\1", s)            # empty links
    s = re.sub(r"\[(.*?)\]\((.*?)\)", r"\1", s)          # links -> label
    s = re.sub(r"^\s*\d+\.\s*", "• ", s, flags=re.M)     # ordered list
    s = re.sub(r"^\s*[-*•]\s*", "• ", s, flags=re.M)
    # numbered markers that nested lists glued onto the following text
    s = re.sub(r"(?<=[\s•])\d+\.\s+(?=[A-Za-zఀ-౿])", "• ", s)
    s = re.sub(r"\n{3,}", "\n\n", s)
    s = re.sub(r"[ \t]+", " ", s)
    return s.strip()


def node_texts(node, out: list[str] | None = None, skip_headings: bool = True) -> list[str]:
    """Flatten myScheme's structured content tree into an ordered list of strings.

    The source mixes shapes: markdown strings, and trees of
    {type: heading_four|list_item|paragraph, children:[...], text: "..."}.
    Headings are dropped by default so only real content lines survive.
    """
    if out is None:
        out = []
    if node is None:
        return out
    if isinstance(node, str):
        for line in clean_md(node).split("\n"):
            line = line.strip()
            if line and line != "•":
                out.append(line.lstrip("• ").strip())
        return out
    if isinstance(node, list):
        for item in node:
            node_texts(item, out, skip_headings)
        return out
    if isinstance(node, dict):
        ntype = str(node.get("type") or "")
        if skip_headings and ntype.startswith("heading"):
            return out
        text = node.get("text")
        if isinstance(text, str) and text.strip():
            out.append(text.strip())
        for key in ("children", "content"):
            if key in node:
                node_texts(node[key], out, skip_headings)
    return out


def bullets(s) -> list[str]:
    """Ordered list of content lines from either a markdown string or a node tree."""
    return node_texts(s)


def label(node) -> str:
    """basicDetails entries are {label, value} objects; sometimes bare strings."""
    if isinstance(node, dict):
        return str(node.get("label") or node.get("value") or "")
    if isinstance(node, list):
        return "; ".join(label(x) for x in node if label(x))
    return str(node or "")


def pick_lang(payload: dict, lang: str) -> dict:
    data = payload.get("data") or {}
    return data.get(lang) or {}


def search_index(filters: list[dict], size: int = 100) -> list[dict]:
    """Search-index records (structured eligibility) for the given filters.

    NOTE: only some filter identifiers are honoured by the endpoint. `beneficiaryState`
    and `level` work; `slug` / `id` / `schemeName` are silently ignored and return the
    default relevance page. Text lookup must use the `keyword` parameter instead.
    """
    import urllib.parse
    q = urllib.parse.quote(json.dumps(filters))
    payload = fetch(f"{BASE}/search/schemes/facets?lang=en&q={q}&size={size}")
    if not payload:
        return []
    hits = (payload.get("data") or {}).get("hits") or {}
    return hits.get("items", [])


def keyword_hits(text: str, size: int = 20) -> list[dict]:
    """Full-text search over the scheme index (the `keyword` parameter works)."""
    import urllib.parse
    payload = fetch(f"{BASE}/search/schemes/facets?lang=en&keyword={urllib.parse.quote(text)}&size={size}")
    if not payload:
        return []
    hits = (payload.get("data") or {}).get("hits") or {}
    return hits.get("items", [])


def _index_page(filters: list[dict], frm: int = 0, size: int = 100) -> list[dict]:
    import urllib.parse
    q = urllib.parse.quote(json.dumps(filters))
    payload = fetch(f"{BASE}/search/schemes/facets?lang=en&q={q}&size={size}&from={frm}")
    if not payload:
        return []
    hits = (payload.get("data") or {}).get("hits") or {}
    return hits.get("items", [])


def build_index(state: str = "Telangana") -> dict[str, dict]:
    """slug -> structured eligibility fields.

    The index holds 5,204 schemes. `page=` is ignored by the endpoint — the offset
    parameter is `from`. Central schemes are 744 (8 pages of 100); the schemes for a
    given state come back in one query via the beneficiaryState filter.
    """
    index: dict[str, dict] = {}

    for frm in range(0, 900, 100):
        items = _index_page([{"identifier": "level", "value": "Central"}], frm=frm)
        if not items:
            break
        for item in items:
            f = item.get("fields") or {}
            slug = f.get("slug")
            if slug:
                index[slug] = f
        if len(items) < 100:
            break
        time.sleep(0.4)

    for item in _index_page([{"identifier": "beneficiaryState", "value": state}]):
        f = item.get("fields") or {}
        slug = f.get("slug")
        if slug:
            index[slug] = f

    return index


def index_fields_for(slug: str, name: str | None, index: dict[str, dict]) -> dict | None:
    """Structured eligibility fields for one scheme.

    Primary path: the prebuilt index. Fallback: keyword search + slug match
    (keyword search is exact but fails on names with odd punctuation).
    """
    if slug in index:
        return index[slug]
    if not name:
        return None
    for attempt in range(2):
        for item in keyword_hits(name):
            f = item.get("fields") or {}
            if f.get("slug") == slug:
                return f
        time.sleep(0.8)
    return None


def build_record(slug: str, index: dict[str, dict]) -> dict | None:
    print(f"\n[{slug}]")
    en_payload = fetch(f"{BASE}/schemes?slug={slug}&lang=en")
    if not en_payload:
        return None
    en = pick_lang(en_payload, "en")
    if not en:
        print(f"    no 'en' payload for {slug} (source detail document empty)", file=sys.stderr)
        return None
    scheme_id = (en_payload.get("data") or {}).get("_id")

    time.sleep(0.7)
    te_payload = fetch(f"{BASE}/schemes?slug={slug}&lang=te")
    te = pick_lang(te_payload, "te") if te_payload else {}

    docs_en, docs_te = [], []
    if scheme_id:
        time.sleep(0.5)
        d_en = fetch(f"{BASE}/schemes/{scheme_id}/documents?lang=en")
        docs_en = bullets(((pick_lang(d_en, "en") or {}).get("documents_required")) if d_en else "")
        time.sleep(0.5)
        d_te = fetch(f"{BASE}/schemes/{scheme_id}/documents?lang=te")
        docs_te = bullets(((pick_lang(d_te, "te") or {}).get("documents_required")) if d_te else "")

    bd_en = en.get("basicDetails") or {}
    bd_te = te.get("basicDetails") or {}
    sc_en = en.get("schemeContent") or {}
    sc_te = te.get("schemeContent") or {}
    el_en = en.get("eligibilityCriteria") or {}
    el_te = te.get("eligibilityCriteria") or {}

    def steps(lang_data):
        raw = lang_data.get("applicationProcess") or []
        texts = []
        if isinstance(raw, list):
            for block in raw:
                texts.extend(bullets(block))
        return texts

    rec = {
        "id": slug,
        "scheme_id": scheme_id,
        "name_en": bd_en.get("schemeName"),
        "name_te": bd_te.get("schemeName"),
        "short_title": bd_en.get("schemeShortTitle"),
        "level": (bd_en.get("level") or {}).get("value"),
        "ministry": label(bd_en.get("nodalMinistryName")),
        "department": label(bd_en.get("nodalDepartmentName")),
        "category": label(bd_en.get("schemeCategory")),
        "sub_category": label(bd_en.get("schemeSubCategory")),
        "scheme_for": bd_en.get("schemeFor"),
        "tags": [label(t) for t in (bd_en.get("tags") or []) if label(t)],
        "target_beneficiaries": label(bd_en.get("targetBeneficiaries")),
        "open_date": bd_en.get("schemeOpenDate"),
        "dbt": bd_en.get("dbtScheme"),
        "brief_en": clean_md(sc_en.get("briefDescription")),
        "brief_te": clean_md(sc_te.get("briefDescription")),
        "objective_en": clean_md(sc_en.get("detailedDescription_md")),
        "objective_te": clean_md(sc_te.get("detailedDescription_md")),
        "benefits_en": clean_md(sc_en.get("benefits_md")),
        "benefits_te": clean_md(sc_te.get("benefits_md")),
        "eligibility_en": bullets(el_en.get("eligibilityDescription_md")),
        "eligibility_te": bullets(el_te.get("eligibilityDescription_md")),
        "exclusions_en": bullets(sc_en.get("exclusions_md")),
        "exclusions_te": bullets(sc_te.get("exclusions_md")),
        "definitions_en": bullets(en.get("schemeDefinitions")),
        "documents_en": docs_en,
        "documents_te": docs_te,
        "application_steps_en": steps(en),
        "application_steps_te": steps(te),
        "references": sc_en.get("references") or [],
        "source_url": f"https://www.myscheme.gov.in/schemes/{slug}",
        "data_source": "myScheme public API (API Setu) - www.myscheme.gov.in/api/apisetu",
        "verified_on": date.today().isoformat(),
    }

    # Apply reviewed bilingual/source corrections after the API snapshot so a
    # future refresh cannot reintroduce stale PMAY-U or unsupported KLP criteria.
    rec.update(SCHEME_OVERRIDES.get(slug, {}))

    # structured eligibility straight from the government's search index
    f = index_fields_for(slug, rec["name_en"], index) or {}
    rec["rules"] = {
        "level": f.get("level"),
        "beneficiary_states": f.get("beneficiaryState") or [],
        "scheme_for": f.get("schemeFor"),
        "age_bounds": VERIFIED_AGE_BOUNDS.get(slug, {}),
        "manual_review": rec.pop("manual_review", None),
        "close_date": f.get("schemeCloseDate"),
        "priority": f.get("priority"),
    }

    # benefit summary: the dedicated benefits block when the source publishes one,
    # otherwise the source's own brief/objective text (never written by an LLM)
    rec["benefit_summary_en"] = rec["benefits_en"] or rec["brief_en"]
    rec["benefit_summary_te"] = rec["benefits_te"] or rec["brief_te"]

    rec["has_benefits"] = bool(rec["benefits_en"])
    rec["has_eligibility"] = bool(rec["eligibility_en"])
    rec["has_documents"] = bool(rec["documents_en"])
    rec["has_telugu"] = bool(rec["benefits_te"] or rec["eligibility_te"])
    rec["has_rules"] = bool(rec["rules"]["age_bounds"] or rec["rules"]["beneficiary_states"])
    rec["complete"] = all([rec["has_benefits"], rec["has_eligibility"],
                           rec["has_documents"], rec["has_rules"]])

    print(f"    name: {rec['name_en']}")
    print(f"    level={rec['level']} benefits={rec['has_benefits']} "
          f"elig={rec['has_eligibility']} docs={rec['has_documents']} "
          f"te={rec['has_telugu']} rules={rec['has_rules']}")
    return rec


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--slugs", help="comma-separated slugs (default: Phase-1 core set)")
    ap.add_argument("--state", help="pull every scheme for a state instead (e.g. Telangana)")
    ap.add_argument("--state-name", default="Telangana",
                    help="state whose schemes should appear in the structured index")
    args = ap.parse_args()

    print(f"building structured index (central + {args.state_name}) ...", flush=True)
    index = build_index(args.state_name)
    print(f"  index holds {len(index)} schemes", flush=True)

    if args.state:
        slugs = [f.get("slug") for f in search_index(
            [{"identifier": "beneficiaryState", "value": args.state}]) if f.get("slug")]
        print(f"state '{args.state}' -> {len(slugs)} schemes")
    elif args.slugs:
        slugs = [s.strip() for s in args.slugs.split(",") if s.strip()]
    else:
        slugs = CORE_SLUGS

    records, failed = [], []
    for slug in slugs:
        rec = build_record(slug, index)
        if rec:
            records.append(rec)
        else:
            failed.append(slug)
        time.sleep(0.5)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8")

    print("\n" + "=" * 60)
    print(f"SAVED {len(records)} records -> {OUT}")
    print(f"complete: {sum(r['complete'] for r in records)} | "
          f"telugu: {sum(r['has_telugu'] for r in records)} | "
          f"rules: {sum(r['has_rules'] for r in records)}")
    if failed:
        print(f"FAILED slugs: {failed}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
