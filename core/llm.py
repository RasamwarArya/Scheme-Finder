"""NVIDIA NIM client — profile extraction and explanation polishing.

Two model tiers, both free:
  FAST    nemotron-3.5-bolt-e4b        0.9 s, non-reasoning  -> profile extraction
  QUALITY minimaxai/minimax-m3.1-flash  ~25 s, reasoning      -> Telugu phrasing

IMPORTANT: reasoning models need max_tokens >= 2000 or the response body comes back
with `content: null` (all budget consumed by reasoning tokens). Measured, not guessed.

The LLM never decides eligibility. It only:
  1. turns a free-text utterance into a structured profile
  2. re-phrases verified government facts into easier language
"""
from __future__ import annotations

import json
import os
import re
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
ENV_FILE = ROOT / "secure" / ".env"

FAST_MODEL = os.environ.get("SF_FAST_MODEL", "nvidia/nemotron-3.5-bolt-e4b")
QUALITY_MODEL = os.environ.get("SF_QUALITY_MODEL", "minimaxai/minimax-m3.1-flash")

_config_cache: dict[str, str] | None = None


def _load_env() -> dict[str, str]:
    global _config_cache
    if _config_cache is not None:
        return _config_cache
    cfg: dict[str, str] = {}
    if ENV_FILE.exists():
        for line in ENV_FILE.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                cfg[k.strip()] = v.strip()
    cfg.setdefault("NVIDIA_NIM_API_KEY", os.environ.get("NVIDIA_NIM_API_KEY", ""))
    cfg.setdefault("NVIDIA_NIM_BASE_URL",
                   os.environ.get("NVIDIA_NIM_BASE_URL", "https://integrate.api.nvidia.com/v1"))
    _config_cache = cfg
    return cfg


def is_configured() -> bool:
    return bool(_load_env().get("NVIDIA_NIM_API_KEY"))


def chat(messages: list[dict], model: str | None = None, max_tokens: int = 900,
         temperature: float = 0.2, timeout: int = 120) -> tuple[str | None, dict]:
    """One chat completion. Returns (content, meta)."""
    cfg = _load_env()
    key = cfg.get("NVIDIA_NIM_API_KEY", "")
    base = cfg.get("NVIDIA_NIM_BASE_URL", "").rstrip("/")
    if not key:
        return None, {"error": "no API key configured"}

    model = model or FAST_MODEL
    body = json.dumps({
        "model": model,
        "messages": messages,
        "max_tokens": max_tokens,
        "temperature": temperature,
    }).encode("utf-8")
    req = urllib.request.Request(
        f"{base}/chat/completions", data=body,
        headers={"Authorization": f"Bearer {key}",
                 "Content-Type": "application/json",
                 "Accept": "application/json"})
    started = time.time()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            payload = json.load(resp)
    except urllib.error.HTTPError as e:
        return None, {"error": f"HTTP {e.code}", "model": model}
    except Exception as e:
        return None, {"error": f"{type(e).__name__}: {e}", "model": model}

    msg = (payload.get("choices") or [{}])[0].get("message") or {}
    content = msg.get("content")
    meta = {
        "model": model,
        "seconds": round(time.time() - started, 2),
        "reasoning_tokens": len(msg.get("reasoning_content") or ""),
        "usage": payload.get("usage"),
    }
    return content, meta


def _extract_json(text: str | None) -> dict | None:
    """Pull a JSON object out of a model response, tolerating fences and prose."""
    if not text:
        return None
    t = text.strip()
    t = re.sub(r"^```(?:json)?", "", t).strip()
    t = re.sub(r"```$", "", t).strip()
    try:
        return json.loads(t)
    except Exception:
        pass
    start = t.find("{")
    if start < 0:
        return None
    depth = 0
    for i in range(start, len(t)):
        if t[i] == "{":
            depth += 1
        elif t[i] == "}":
            depth -= 1
            if depth == 0:
                try:
                    return json.loads(t[start:i + 1])
                except Exception:
                    return None
    return None


PROFILE_PROMPT = """You extract a beneficiary profile from what a person said.

Return ONLY a JSON object, no markdown, no explanation. Use exactly these keys:
"age" (integer or null), "gender" ("male"|"female"|"other"|null),
"state" (Indian state name or null), "occupation" (short lowercase string or null),
"land_acres" (number or null), "annual_income" (integer rupees or null),
"caste_category" (one of: sc, st, obc, general, ews, minority, null),
"disability" (true/false/null), "widowed" (true/false/null),
"family_type" ("Family"|"Individual"|null), "family_type_stated" (true/false),
"language" ("te"|"en").

Rules:
- Use null when the person did not say it. Never guess.
- "family_type" MUST be null unless the person explicitly said a family word
  ("family", "my family", "ఇంటి కుటుంబం"). Set "family_type_stated" true only in that case.
  A person talking about their own land or income is NOT a statement about family type.
- Convert colloquial Telugu or English to these fields.
- A district name belongs to its state (Warangal, Nizamabad, Karimnagar -> Telangana;
  Guntur, Rajahmundry, Visakhapatnam -> Andhra Pradesh).
- "land" means land holding in acres. "acre"/"ఎకరాలు" -> acres.
- Detect the language actually spoken: "te" if Telugu, else "en".

Person said: "%s"

JSON:"""


def extract_profile(utterance: str, model: str | None = None) -> tuple[dict[str, Any], dict]:
    """Turn a spoken sentence into a structured profile."""
    text, meta = chat(
        [{"role": "user", "content": PROFILE_PROMPT % utterance}],
        model=model or FAST_MODEL, max_tokens=400, temperature=0.1, timeout=90)
    data = _extract_json(text)
    if data is None:
        return {}, {**meta, "error": "profile JSON not parseable"}
    clean: dict[str, Any] = {}
    for key in ("age", "gender", "state", "occupation", "land_acres", "annual_income",
                "caste_category", "disability", "widowed", "family_type", "language"):
        clean[key] = data.get(key)
    # family_type is only trusted when the person actually said a family word
    clean["family_type_stated"] = bool(data.get("family_type_stated")) and \
        bool(clean.get("family_type"))
    # coerce types the model may have returned as strings
    for key in ("age", "annual_income"):
        v = clean.get(key)
        if v is not None:
            try:
                clean[key] = int(float(str(v).replace(",", "")))
            except (TypeError, ValueError):
                clean[key] = None
    v = clean.get("land_acres")
    if v is not None:
        try:
            clean["land_acres"] = float(v)
        except (TypeError, ValueError):
            clean["land_acres"] = None
    lang = (clean.get("language") or "").lower()
    clean["language"] = "te" if lang.startswith("te") else "en"
    return clean, meta


EXPLAIN_PROMPT = """You rewrite government scheme information so a rural user can understand it.

RULES — follow exactly:
1. Use ONLY the facts written below. Do not add, guess or change any amount, document,
   date or eligibility condition. If a fact is not in the text, leave it out.
2. Keep every number exactly as given.
3. Write simple sentences a 6th-standard reader can follow. No jargon.
4. Reply with the rewritten text only.

SCHEME FACTS (from the Government of India / state portal):
%s

Rewrite this for the person (%s):
%s"""


def explain_scheme(scheme: dict, audience: str = "a rural user in Telangana",
                   language: str = "te", model: str | None = None) -> tuple[str | None, dict]:
    """Re-phrase verified scheme facts into simpler language."""
    facts_en = scheme.get("benefit_summary_en") or ""
    facts_te = scheme.get("benefit_summary_te") or ""
    elig = scheme.get("eligibility_en") or []
    docs = scheme.get("documents_en") or []
    block = "\n".join(filter(None, [
        f"Benefit: {facts_en}",
        f"Eligibility: {' '.join(elig[:3])}",
        f"Documents required: {', '.join(docs[:8])}",
        f"Official Telugu text: {facts_te}",
    ]))
    if language == "te":
        instr = ("Write the answer in Telugu. Keep all numbers, amounts and document "
                 "names exactly as given in the facts above.")
    else:
        instr = "Write the answer in simple English."
    prompt = EXPLAIN_PROMPT % (block, audience, instr)
    return chat([{"role": "user", "content": prompt}],
                model=model or QUALITY_MODEL, max_tokens=2500, temperature=0.3, timeout=180)


def health() -> dict[str, Any]:
    cfg = _load_env()
    if not cfg.get("NVIDIA_NIM_API_KEY"):
        return {"configured": False, "models": 0}
    try:
        req = urllib.request.Request(
            f"{cfg['NVIDIA_NIM_BASE_URL'].rstrip('/')}/models",
            headers={"Authorization": f"Bearer {cfg['NVIDIA_NIM_API_KEY']}"})
        with urllib.request.urlopen(req, timeout=25) as resp:
            data = json.load(resp)
        return {"configured": True, "models": len(data.get("data", [])),
                "fast_model": FAST_MODEL, "quality_model": QUALITY_MODEL}
    except Exception as e:
        return {"configured": True, "error": f"{type(e).__name__}: {e}"}


if __name__ == "__main__":
    print(json.dumps(health(), indent=2))
