"""
tts_service.py
==============
Text-to-Speech using gTTS (Google Text-to-Speech).
Supports Hindi and Marathi.
Returns base64-encoded MP3 for easy JSON transport.
"""

import io
import base64
import logging
import hashlib
from typing import Optional

logger = logging.getLogger(__name__)

# Simple in-memory cache for repeated phrases
_tts_cache: dict = {}
CACHE_MAX_SIZE = 50  # Keep last 50 audio items


def generate_speech(text: str, lang: str = "MAR") -> dict:
    """
    Convert text to speech audio.

    Args:
        text: The text to speak
        lang: 'MAR' for Marathi, 'HIN' for Hindi

    Returns:
        dict with keys: audio_b64, mime_type, duration_estimate_s, is_mock
    """
    if not text or not text.strip():
        return _empty_audio_response()

    # Map our lang codes to gTTS language codes
    gtts_lang = "mr" if lang == "MAR" else "hi"

    # Check cache first
    cache_key = hashlib.md5(f"{text[:100]}{gtts_lang}".encode()).hexdigest()
    if cache_key in _tts_cache:
        logger.debug("TTS cache hit")
        return _tts_cache[cache_key]

    result = _generate_with_gtts(text, gtts_lang)

    # Cache result
    if not result.get("is_mock") and len(_tts_cache) < CACHE_MAX_SIZE:
        _tts_cache[cache_key] = result

    return result


def _generate_with_gtts(text: str, lang_code: str) -> dict:
    """Generate speech using gTTS."""
    try:
        from gtts import gTTS

        # Limit text length for performance
        text_to_speak = text[:500] if len(text) > 500 else text

        tts = gTTS(text=text_to_speak, lang=lang_code, slow=False)

        # Write to buffer
        audio_buffer = io.BytesIO()
        tts.write_to_fp(audio_buffer)
        audio_buffer.seek(0)

        audio_bytes = audio_buffer.read()
        audio_b64 = base64.b64encode(audio_bytes).decode("utf-8")

        # Estimate duration (rough: ~150 words/min average for Hindi)
        word_count = len(text_to_speak.split())
        duration_est = round((word_count / 150) * 60, 1)

        logger.info(f"✅ TTS generated: {len(audio_bytes)} bytes, ~{duration_est}s")

        return {
            "audio_b64": audio_b64,
            "mime_type": "audio/mpeg",
            "size_bytes": len(audio_bytes),
            "duration_estimate_s": duration_est,
            "is_mock": False,
            "lang": lang_code,
        }

    except ImportError:
        logger.warning("⚠️  gTTS not installed. Returning silent audio.")
        return _empty_audio_response(reason="gTTS not installed")
    except Exception as e:
        logger.error(f"❌ TTS generation failed: {e}")
        return _empty_audio_response(reason=str(e))


def _empty_audio_response(reason: str = None) -> dict:
    """Return a silent/empty audio response for fallback."""
    # 1-second silent MP3 (minimal valid file)
    SILENT_MP3_B64 = (
        "SUQzBAAAAAAAI1RTU0UAAAAPAAADTGF2ZjU4Ljc2LjEwMAAAAAAAAAAAAAAA"
        "//tQwAAAAAAAAAAAAAAAAAAAAAAASW5mbwAAAA8AAAACAAABIADAwMDA"
        "wMDAwMDAwMDAwMDAwMDAwMDMzMzMzMzMzMzMzMzMzMzMzMzMzMzM"
    )

    return {
        "audio_b64": SILENT_MP3_B64,
        "mime_type": "audio/mpeg",
        "size_bytes": 0,
        "duration_estimate_s": 0,
        "is_mock": True,
        "reason": reason,
    }


def get_tts_status() -> dict:
    """Health check for TTS service."""
    try:
        from gtts import gTTS
        available = True
    except ImportError:
        available = False

    return {
        "service": "TTS (Text-to-Speech)",
        "engine": "gTTS (Google)",
        "available": available,
        "languages": ["mr (Marathi)", "hi (Hindi)"],
        "status": "ready" if available else "fallback_mode",
    }
