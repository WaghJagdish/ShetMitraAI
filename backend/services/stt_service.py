"""
stt_service.py
==============
Speech-to-Text using OpenAI Whisper (HuggingFace model).
Supports Hindi, Marathi, and English.
Falls back gracefully if model is unavailable.
"""

import io
import logging
import tempfile
import os
from pathlib import Path

logger = logging.getLogger(__name__)

# Lazy-load whisper to avoid blocking startup
_whisper_model = None
_whisper_available = None


def _load_whisper():
    """Lazy load Whisper model on first use."""
    global _whisper_model, _whisper_available

    if _whisper_available is not None:
        return _whisper_available

    try:
        import whisper
        logger.info("Loading Whisper tiny model... (first load may take 10-15s)")
        _whisper_model = whisper.load_model("tiny")
        _whisper_available = True
        logger.info("✅ Whisper model loaded successfully")
    except ImportError:
        logger.warning("⚠️  openai-whisper not installed. Using mock STT.")
        _whisper_available = False
    except Exception as e:
        logger.error(f"❌ Failed to load Whisper: {e}")
        _whisper_available = False

    return _whisper_available


def transcribe_audio(audio_bytes: bytes, language: str = None) -> dict:
    """
    Transcribe audio bytes to text.

    Args:
        audio_bytes: Raw audio data (WAV, MP3, WebM, OGG)
        language: Hint for 'hi' (Hindi) or 'mr' (Marathi). None = auto-detect.

    Returns:
        dict with keys: text, language, confidence, is_mock
    """
    if not audio_bytes or len(audio_bytes) < 100:
        return {
            "text": "",
            "language": "unknown",
            "confidence": 0.0,
            "is_mock": True,
            "error": "Empty or too-short audio",
        }

    whisper_ready = _load_whisper()

    if whisper_ready and _whisper_model:
        return _transcribe_with_whisper(audio_bytes, language)
    else:
        return _mock_transcription()


def _transcribe_with_whisper(audio_bytes: bytes, language: str = None) -> dict:
    """Real Whisper transcription."""
    try:
        import whisper
        import numpy as np

        # Write to temp file (Whisper needs a file path)
        suffix = ".webm"
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            tmp.write(audio_bytes)
            tmp_path = tmp.name

        try:
            # Whisper transcription options
            options = {
                "task": "transcribe",
                "fp16": False,  # CPU-safe
            }

            # Language hint improves accuracy for Hindi/Marathi
            if language == "hi":
                options["language"] = "hi"
            elif language == "mr":
                options["language"] = "hi"  # Whisper uses 'hi' for Devanagari
            # None = auto-detect

            result = _whisper_model.transcribe(tmp_path, **options)

            text = result.get("text", "").strip()
            detected_lang = result.get("language", "unknown")

            logger.info(f"Whisper transcribed: '{text[:50]}...' (lang: {detected_lang})")

            return {
                "text": text,
                "language": detected_lang,
                "confidence": 0.85,  # Whisper doesn't expose confidence directly
                "is_mock": False,
                "segments": len(result.get("segments", [])),
            }

        finally:
            # Clean up temp file
            try:
                os.unlink(tmp_path)
            except Exception:
                pass

    except Exception as e:
        logger.error(f"Whisper transcription failed: {e}")
        return _mock_transcription(error=str(e))


def _mock_transcription(error: str = None) -> dict:
    """
    Mock transcription for demo/fallback.
    Returns realistic farmer queries in rotation.
    """
    import random
    mock_queries = [
        "सोयाबीन कधी विकू? आजचा भाव काय आहे?",
        "माझ्या शेतासाठी कोणते पीक चांगले?",
        "पुढील आठवड्यात पाऊस येणार का?",
        "कापसाचा भाव कधी वाढणार?",
        "ट्रॅक्टर अनुदान योजनेसाठी अर्ज कसा करायचा?",
        "माती परीक्षण कधी आणि कसे करायचे?",
        "कांद्याचा सध्याचा बाजार भाव सांगा",
    ]

    return {
        "text": random.choice(mock_queries),
        "language": "mr",
        "confidence": 0.70,
        "is_mock": True,
        "error": error,
        "note": "Mock response - Whisper model not available",
    }


def get_stt_status() -> dict:
    """Health check for STT service."""
    whisper_ready = _load_whisper()
    return {
        "service": "STT (Speech-to-Text)",
        "model": "openai/whisper-tiny",
        "available": whisper_ready,
        "languages_supported": ["hi", "mr", "en"],
        "status": "ready" if whisper_ready else "fallback_mode",
    }
