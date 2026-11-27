"""Corpus loader — reads the verified scheme corpus.

The corpus is produced by `scripts/fetch_schemes.py` from the myScheme public API
(API Setu). Every scheme fact in it is verbatim government text; nothing here is
generated. This module only loads and indexes it.
"""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
DATA_FILE = ROOT / "data" / "schemes.json"

# Demographic keys used by the source index for age bands.
CASTE_KEYS = {
    "sc": "sc",
    "st": "st",
    "obc": "obc",
    "general": "general",
    "ews": "ews",
    "minority": "ews",
}
GENDER_KEYS = {"male": "male", "female": "female"}


def normalise_caste(value: str | None) -> str | None:
    if not value:
        return None
    v = value.strip().lower()
    if v in CASTE_KEYS:
        return CASTE_KEYS[v]
    for key, canon in CASTE_KEYS.items():
        if key in v:
            return canon
    return None


def normalise_gender(value: str | None) -> str | None:
    if not value:
        return None
    v = value.strip().lower()
    if v in GENDER_KEYS:
        return GENDER_KEYS[v]
    if v in ("m", "male", "man"):
        return "male"
    if v in ("f", "female", "woman"):
        return "female"
    if "trans" in v:
        return "other"
    return None


def normalise_state(value: str | None) -> str | None:
    if not value:
        return None
    v = value.strip()
    for name in ("Telangana", "Andhra Pradesh", "Tamil Nadu", "Karnataka", "Maharashtra",
                 "Odisha", "Kerala", "Uttar Pradesh", "Madhya Pradesh", "Rajasthan",
                 "West Bengal", "Bihar", "Jharkhand", "Chhattisgarh", "Haryana", "Punjab",
                 "Himachal Pradesh", "Uttarakhand", "Goa", "Assam", "Gujarat"):
        if name.lower() == v.lower():
            return name
    lowered = v.lower()
    for name in ("telangana", "andhra pradesh", "tamil nadu", "karnataka", "maharashtra"):
        if name in lowered:
            return name.title()
    return None


@lru_cache(maxsize=1)
def load_corpus(path: str | None = None) -> tuple[dict[str, Any], ...]:
    """Load the corpus as an immutable tuple of scheme records."""
    file = Path(path) if path else DATA_FILE
    if not file.exists():
        raise FileNotFoundError(
            f"scheme corpus not found at {file}. Run: python scripts/fetch_schemes.py"
        )
    data = json.loads(file.read_text(encoding="utf-8"))
    return tuple(data)


def get_scheme(slug: str) -> dict[str, Any] | None:
    for rec in load_corpus():
        if rec["id"] == slug:
            return dict(rec)
    return None


def corpus_stats() -> dict[str, Any]:
    recs = load_corpus()
    return {
        "total": len(recs),
        "central": sum(1 for r in recs if r.get("level") == "central"),
        "state": sum(1 for r in recs if r.get("level") == "state"),
        "telugu": sum(1 for r in recs if r.get("has_telugu")),
        "with_rules": sum(1 for r in recs if r.get("has_rules")),
        "complete": sum(1 for r in recs if r.get("complete")),
        "verified_on": recs[0]["verified_on"] if recs else None,
    }


if __name__ == "__main__":
    print(json.dumps(corpus_stats(), indent=2))
