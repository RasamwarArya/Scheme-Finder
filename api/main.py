"""FastAPI backend for the Scheme Finder.

Routes
  GET  /                     static frontend (the public website)
  GET  /api/health           status of corpus, LLM, speech engines
  GET  /api/schemes          list of schemes (summary view)
  GET  /api/schemes/{id}     one full scheme
  POST /api/profile          free-text utterance  -> structured profile (LLM)
  POST /api/match            profile              -> eligibility decisions (rules only)
  POST /api/explain          scheme + language    -> simpler wording (LLM, facts unchanged)
  POST /api/tts              text + language      -> mp3 audio
  POST /api/transcribe       audio                -> text (Whisper, offline)

The matching route never calls the LLM. That split is the whole point of the design.
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from fastapi import FastAPI, File, Form, UploadFile  # noqa: E402
from fastapi.middleware.cors import CORSMiddleware  # noqa: E402
from fastapi.responses import FileResponse, JSONResponse, Response  # noqa: E402
from fastapi.staticfiles import StaticFiles  # noqa: E402
from pydantic import BaseModel, Field  # noqa: E402

from core import llm, speech  # noqa: E402
from core.corpus import corpus_stats, get_scheme, load_corpus  # noqa: E402
from core.eligibility import MATCH, Profile, match, summary  # noqa: E402

app = FastAPI(title="Scheme Finder API", version="1.0.0",
              description="Voice-first government scheme discovery for rural users")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

WEB_DIR = ROOT / "web"
if WEB_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(WEB_DIR)), name="static")


# ---------------------------------------------------------------- models
class ProfileIn(BaseModel):
    age: int | None = None
    gender: str | None = None
    state: str | None = None
    caste: str | None = None
    occupation: str | None = None
    land_acres: float | None = None
    annual_income: int | None = None
    disability: bool | None = None
    widowed: bool | None = None
    family_type: str | None = None
    family_type_stated: bool = False
    language: str = "en"
    raw_utterance: str = ""

    def to_profile(self) -> Profile:
        return Profile(**self.model_dump())


class UtteranceIn(BaseModel):
    utterance: str = Field(min_length=1)
    language: str | None = None


class ExplainIn(BaseModel):
    scheme_id: str
    language: str = "te"
    use_llm: bool = True


class TtsIn(BaseModel):
    text: str
    language: str = "te"


# ---------------------------------------------------------------- routes
@app.get("/api/health")
def health():
    return {
        "status": "ok",
        "corpus": corpus_stats(),
        "llm": llm.health(),
        "speech": speech.status(),
    }


@app.get("/api/schemes")
def schemes(level: str | None = None, state: str | None = None):
    out = []
    for rec in load_corpus():
        if level and rec.get("level") != level:
            continue
        if state and state.lower() not in " ".join(
                rec.get("rules", {}).get("beneficiary_states") or []).lower():
            continue
        out.append({
            "id": rec["id"],
            "name_en": rec.get("name_en"),
            "name_te": rec.get("name_te"),
            "short_title": rec.get("short_title"),
            "level": rec.get("level"),
            "ministry": rec.get("ministry"),
            "category": rec.get("category"),
            "scheme_for": rec.get("scheme_for"),
            "benefit_summary_en": rec.get("benefit_summary_en"),
            "benefit_summary_te": rec.get("benefit_summary_te"),
            "source_url": rec.get("source_url"),
            "verified_on": rec.get("verified_on"),
            "states": rec.get("rules", {}).get("beneficiary_states") or [],
        })
    return {"count": len(out), "schemes": out}


@app.get("/api/schemes/{scheme_id}")
def scheme_detail(scheme_id: str):
    rec = get_scheme(scheme_id)
    if not rec:
        return JSONResponse({"error": "scheme not found"}, status_code=404)
    return rec


@app.post("/api/profile")
def profile(utterance: UtteranceIn):
    """Free text -> structured profile. This is the only route that calls the LLM for input."""
    data, meta = llm.extract_profile(utterance.utterance)
    if not data:
        return JSONResponse(
            {"error": "could not extract a profile", "detail": meta,
             "fallback": {"raw_utterance": utterance.utterance}},
            status_code=503)
    p = Profile(
        age=data.get("age"), gender=data.get("gender"), state=data.get("state"),
        caste=data.get("caste_category"), occupation=data.get("occupation"),
        land_acres=data.get("land_acres"), annual_income=data.get("annual_income"),
        disability=data.get("disability"), widowed=data.get("widowed"),
        family_type=data.get("family_type"),
        family_type_stated=bool(data.get("family_type_stated")),
        language=data.get("language", "en"),
        raw_utterance=utterance.utterance,
    )
    return {"profile": p.to_dict(), "llm": meta, "result": summary(p)}


@app.post("/api/match")
def api_match(profile_in: ProfileIn):
    """Deterministic eligibility. No LLM anywhere in this path."""
    p = profile_in.to_profile()
    result = summary(p)
    result["matched"] = [d for d in result["decisions"] if d["status"] == MATCH]
    return result


@app.post("/api/explain")
def explain(body: ExplainIn):
    rec = get_scheme(body.scheme_id)
    if not rec:
        return JSONResponse({"error": "scheme not found"}, status_code=404)
    lang = "te" if body.language == "te" else "en"

    if not body.use_llm:
        text = rec.get("benefit_summary_te") if lang == "te" else rec.get("benefit_summary_en")
        return {"scheme_id": body.scheme_id, "language": lang, "text": text,
                "source": "government text (no LLM)"}

    text, meta = llm.explain_scheme(rec, language=lang)
    if not text:
        fallback = rec.get("benefit_summary_te") if lang == "te" else rec.get("benefit_summary_en")
        return {"scheme_id": body.scheme_id, "language": lang, "text": fallback,
                "source": "government text (LLM unavailable)", "llm": meta}
    return {"scheme_id": body.scheme_id, "language": lang, "text": text,
            "source": "LLM re-phrasing of verified facts", "llm": meta}


@app.post("/api/tts")
def tts(body: TtsIn):
    audio = speech.speak(body.text, lang=body.language)
    if not audio:
        return JSONResponse({"error": "TTS unavailable"}, status_code=503)
    return Response(content=audio, media_type="audio/mpeg",
                    headers={"Content-Disposition": "inline; filename=speech.mp3"})


@app.post("/api/transcribe")
async def transcribe(file: UploadFile = File(...), language: str = Form("")):
    data = await file.read()
    result = speech.transcribe(data, language=language or None)
    if result.get("error"):
        return JSONResponse(result, status_code=503)
    return result


@app.get("/")
def index():
    page = WEB_DIR / "index.html"
    if page.exists():
        return FileResponse(str(page))
    return {"message": "Scheme Finder API", "docs": "/docs", "health": "/api/health"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
