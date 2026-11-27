"""Parity test: the browser rule engine (web/app.js) must agree with the Python
rule engine (core/eligibility.py), scheme for scheme, for every profile.

This is the test that would have caught the `const reasons` bug: a sparse profile
(no age, no state) made the JavaScript engine throw, so the website rendered
nothing while the API answered correctly.

Run:  python tests/test_parity.py
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from core.corpus import load_corpus  # noqa: E402
from core.eligibility import Profile, match  # noqa: E402

PROFILES = [
    # the sparse profile that broke the website
    {"age": None, "gender": None, "state": None, "caste": None, "occupation": "student",
     "land_acres": None, "annual_income": None, "disability": None, "widowed": None,
     "family_type": None, "family_type_stated": False, "language": "en"},
    # completely empty
    {},
    # typical
    {"age": 45, "gender": "male", "state": "Telangana", "caste": None,
     "occupation": "farmer", "land_acres": 2, "annual_income": 80000,
     "disability": None, "widowed": None, "family_type": None,
     "family_type_stated": False, "language": "en"},
    # woman, older, landless
    {"age": 58, "gender": "female", "state": "Telangana", "caste": None,
     "occupation": None, "land_acres": None, "annual_income": None,
     "disability": None, "widowed": True, "family_type": "individual",
     "family_type_stated": True, "language": "te"},
    # young Dalit woman
    {"age": 22, "gender": "female", "state": "Telangana", "caste": "sc",
     "occupation": "student", "land_acres": None, "annual_income": None,
     "disability": None, "widowed": None, "family_type": None,
     "family_type_stated": False, "language": "en"},
    # out-of-state
    {"age": 30, "gender": "male", "state": "Kerala", "caste": "oc",
     "occupation": "farmer", "land_acres": 5, "annual_income": 120000,
     "disability": None, "widowed": None, "family_type": None,
     "family_type_stated": False, "language": "en"},
    # family type stated, disabled
    {"age": 40, "gender": "male", "state": "Telangana", "caste": None,
     "occupation": "labour", "land_acres": None, "annual_income": None,
     "disability": True, "widowed": None, "family_type": "family",
     "family_type_stated": True, "language": "en"},
    # age only
    {"age": 19, "gender": None, "state": None, "caste": None, "occupation": None,
     "land_acres": None, "annual_income": None, "disability": None, "widowed": None,
     "family_type": None, "family_type_stated": False, "language": "en"},
    # gender only
    {"age": None, "gender": "male", "state": None, "caste": None, "occupation": None,
     "land_acres": None, "annual_income": None, "disability": None, "widowed": None,
     "family_type": None, "family_type_stated": False, "language": "en"},
    # family type INFERRED by the model, not stated by the user.
    # The engine must not use this to rule a family scheme out.
    {"age": 45, "gender": "male", "state": "Telangana", "caste": None,
     "occupation": "farmer", "land_acres": 2, "annual_income": 80000,
     "disability": None, "widowed": None, "family_type": "individual",
     "family_type_stated": False, "language": "en"},
    # state only
    {"age": None, "gender": None, "state": "Telangana", "caste": None, "occupation": None,
     "land_acres": None, "annual_income": None, "disability": None, "widowed": None,
     "family_type": None, "family_type_stated": False, "language": "en"},
    # caste only
    {"age": None, "gender": None, "state": None, "caste": "sc", "occupation": None,
     "land_acres": None, "annual_income": None, "disability": None, "widowed": None,
     "family_type": None, "family_type_stated": False, "language": "en"},
]


def main() -> int:
    node = shutil_which_node()
    if not node:
        print("SKIP - node is not on PATH, cannot run the JavaScript engine")
        return 0

    schemes = list(load_corpus())

    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as fh:
        json.dump(PROFILES, fh, ensure_ascii=False)
        prof_path = fh.name

    res = subprocess.run(
        [node, str(ROOT / "tests" / "parity_runner.js"), prof_path],
        capture_output=True, text=True, timeout=180,
    )
    if res.returncode != 0:
        print("FAIL - the JavaScript engine crashed:\n" + res.stderr[:2000])
        return 1

    js_out = json.loads(res.stdout)

    failures = 0
    checks = 0
    for idx, profile in enumerate(PROFILES):
        py_decisions = match(Profile(**profile), schemes)
        js_decisions = js_out[idx]
        py_by_id = {d.scheme_id: d for d in py_decisions}
        js_by_id = {d["id"]: d for d in js_decisions}

        if set(py_by_id) != set(js_by_id):
            print(f"FAIL profile {idx}: scheme sets differ "
                  f"(python {len(py_by_id)}, javascript {len(js_by_id)})")
            failures += 1
            continue

        for sid in py_by_id:
            checks += 1
            py_status = py_by_id[sid].status
            js_status = js_by_id[sid]["status"]
            if py_status != js_status:
                print(f"FAIL profile {idx} scheme {sid}: "
                      f"python={py_status} javascript={js_status}")
                failures += 1
            else:
                py_reasons = len(py_by_id[sid].reasons)
                js_reasons = len(js_by_id[sid].get("reasons", []))
                if py_reasons != js_reasons:
                    print(f"FAIL profile {idx} scheme {sid}: reason count differs "
                          f"(python {py_reasons}, javascript {js_reasons})")
                    failures += 1

    print(f"parity: {checks} scheme decisions compared across {len(PROFILES)} profiles")
    if failures:
        print(f"PARITY FAILED - {failures} disagreement(s)")
        return 1
    print("PARITY OK - the browser engine and the Python engine agree on every decision")
    return 0


def shutil_which_node() -> str | None:
    import shutil
    return shutil.which("node")


if __name__ == "__main__":
    sys.exit(main())
