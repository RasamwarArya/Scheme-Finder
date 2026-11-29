"""Generate the static-site snapshot of the corpus.

The public website on GitHub Pages has no Python backend, so it ships a slim JSON
copy of the corpus and runs the same eligibility rules in JavaScript. This script
keeps the two in step: it derives the snapshot from the same verified source file.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "schemes.json"
DST = ROOT / "web" / "data" / "schemes.json"

KEEP = ("id", "name_en", "name_te", "short_title", "level", "ministry", "category",
        "scheme_for", "benefit_summary_en", "benefit_summary_te", "brief_en",
        "brief_te", "eligibility_en", "eligibility_te", "exclusions_en",
        "exclusions_te", "documents_en", "documents_te", "application_steps_en",
        "application_steps_te", "source_url", "official_sources", "verified_on")


def main() -> None:
    records = json.loads(SRC.read_text(encoding="utf-8"))
    slim = []
    for rec in records:
        item = {k: rec.get(k) for k in KEEP}
        item["rules"] = {
            "level": rec.get("rules", {}).get("level"),
            "beneficiary_states": rec.get("rules", {}).get("beneficiary_states") or [],
            "scheme_for": rec.get("rules", {}).get("scheme_for"),
            "age_bounds": rec.get("rules", {}).get("age_bounds") or {},
            "manual_review": rec.get("rules", {}).get("manual_review"),
        }
        slim.append(item)

    DST.parent.mkdir(parents=True, exist_ok=True)
    DST.write_text(json.dumps(slim, ensure_ascii=False, indent=1), encoding="utf-8")
    size = DST.stat().st_size / 1024
    print(f"wrote {len(slim)} schemes -> {DST} ({size:.1f} KB)")

    total_age = sum(len(s["rules"]["age_bounds"]) for s in slim)
    print(f"age-bound groups carried: {total_age}")


if __name__ == "__main__":
    main()
