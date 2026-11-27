"""Speech: Whisper speech-to-text (offline) and gTTS text-to-speech.

STT runs locally through faster-whisper — no key, no network at inference time, and it
handles Telugu. The `tiny` and `small` model weights are already cached on this machine.

TTS uses Google Translate's gTTS endpoint, which needs internet but no key.
"""
from __future__ import annotations

import io
import os
import tempfile
from typing import Any

_whisper_model = None
_whisper_size = os.environ.get("SF_WHISPER_SIZE", "small")


def _get_whisper():
    """Load the faster-whisper model once and keep it warm."""
    global _whisper_model
    if _whisper_model is None:
        from faster_whisper import WhisperModel
        _whisper_model = WhisperModel(_whisper_size, device="cpu", compute_type="int8")
    return _whisper_model


def transcribe(audio_bytes: bytes, language: str | None = None) -> dict[str, Any]:
    """Transcribe an audio clip (wav/mp3/webm/ogg/m4a)."""
    if not audio_bytes:
        return {"text": "", "error": "empty audio"}
    suffix = ".webm"
    tmp_path = None
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            tmp.write(audio_bytes)
            tmp_path = tmp.name
        model = _get_whisper()
        segments, info = model.transcribe(
            tmp_path,
            language=language if language in ("te", "en") else None,
            task="transcribe",
            vad_filter=True,
            beam_size=1,
        )
        parts = []
        for seg in segments:
            parts.append(seg.text.strip())
        return {
            "text": " ".join(p for p in parts if p).strip(),
            "language": getattr(info, "language", None),
            "language_probability": round(getattr(info, "language_probability", 0) or 0, 3),
            "duration": round(getattr(info, "duration", 0) or 0, 2),
            "model": f"faster-whisper-{_whisper_size}",
        }
    except Exception as e:
        return {"text": "", "error": f"{type(e).__name__}: {e}"}
    finally:
        if tmp_path:
            try:
                os.unlink(tmp_path)
            except OSError:
                pass


def speak(text: str, lang: str = "te") -> bytes | None:
    """Render text to MP3 bytes with gTTS. Returns None if it fails."""
    if not text.strip():
        return None
    try:
        from gtts import gTTS
    except Exception:
        return None
    tts = gTTS(text=text, lang="te" if lang == "te" else "en", slow=False)
    buf = io.BytesIO()
    tts.write_to_fp(buf)
    return buf.getvalue()


def stt_available() -> bool:
    try:
        import faster_whisper  # noqa: F401
        return True
    except Exception:
        return False


def tts_available() -> bool:
    try:
        import gtts  # noqa: F401
        return True
    except Exception:
        return False


def status() -> dict[str, Any]:
    return {
        "stt": stt_available(),
        "stt_model": f"faster-whisper-{_whisper_size}",
        "tts": tts_available(),
        "tts_engine": "gTTS",
    }
