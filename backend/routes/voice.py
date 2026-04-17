"""
voice.py — /voice route
=======================
Handles audio upload → STT → GIS → LLM → TTS pipeline.
"""

import logging
from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from fastapi.responses import JSONResponse

from backend.services.stt_service import transcribe_audio
from backend.services.tts_service import generate_speech
from backend.services.llm_service import generate_response
from backend.services.gis_service import build_context

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/voice")
async def voice_query(
    audio: UploadFile = File(...),
    lang: str = Form(default="MAR"),
    location: str = Form(default="Nagpur"),
):
    """
    Full voice pipeline: audio → transcript → AI response → speech.

    Request (multipart/form-data):
        - audio: audio file (WebM/WAV/MP3)
        - lang: 'MAR' or 'HIN'
        - location: district name (e.g., 'Nagpur', 'Nashik')

    Response JSON:
        - transcript: recognized text
        - response: AI-generated advice
        - audio_b64: base64 MP3 of spoken response
        - gis_data: structured data used for response
        - pipeline_status: which services were real vs mock
    """
    try:
        # ── STEP 1: Read audio bytes ──────────────────────────────────────
        audio_bytes = await audio.read()
        logger.info(f"Voice request: {len(audio_bytes)} bytes, lang={lang}, loc={location}")

        if not audio_bytes:
            raise HTTPException(status_code=400, detail="Empty audio file received")

        # ── STEP 2: Speech-to-Text ────────────────────────────────────────
        stt_result = transcribe_audio(audio_bytes, language="hi" if lang == "HIN" else "mr")
        transcript = stt_result.get("text", "")

        if not transcript.strip():
            # Still return a valid response even with empty transcript
            transcript = "शेतमित्र, मला माझ्या शेताबद्दल माहिती द्या."
            logger.warning("Empty transcript — using default query")

        logger.info(f"Transcript: '{transcript}'")

        # ── STEP 3: GIS Context ───────────────────────────────────────────
        gis_context = build_context(transcript, location)
        logger.info(f"GIS intents detected: {gis_context.get('intents')}")

        # ── STEP 4: LLM Response ──────────────────────────────────────────
        llm_result = generate_response(transcript, gis_context, lang)
        ai_response = llm_result.get("response", get_fallback_text(lang))

        # ── STEP 5: Text-to-Speech ────────────────────────────────────────
        tts_result = generate_speech(ai_response, lang)

        # ── STEP 6: Build Response ────────────────────────────────────────
        return JSONResponse(content={
            "success": True,
            "transcript": transcript,
            "response": ai_response,
            "audio_b64": tts_result.get("audio_b64", ""),
            "mime_type": tts_result.get("mime_type", "audio/mpeg"),
            "duration_s": tts_result.get("duration_estimate_s", 0),
            "gis_data": {
                "location": gis_context.get("location"),
                "soil_type": gis_context.get("soil_type"),
                "weather": gis_context.get("weather"),
                "ndvi": gis_context.get("ndvi"),
                "mandi_prices": gis_context.get("mandi_prices", [])[:3],
                "intents": gis_context.get("intents", []),
            },
            "pipeline_status": {
                "stt": "real" if not stt_result.get("is_mock") else "mock",
                "llm": llm_result.get("source", "unknown"),
                "tts": "real" if not tts_result.get("is_mock") else "mock",
            },
        })

    except HTTPException:
        raise
    except Exception as e:
        logger.exception(f"Voice pipeline error: {e}")
        # NEVER break the flow — return a graceful fallback
        return _emergency_fallback(lang, str(e))


def _emergency_fallback(lang: str, error_detail: str) -> JSONResponse:
    """Nuclear fallback — something critical failed."""
    if lang == "MAR":
        msg = "क्षमा करा, तांत्रिक अडचण आली आहे. कृपया पुन्हा प्रयत्न करा. आपल्या प्रश्नासाठी जवळच्या कृषी केंद्राशी संपर्क साधा."
    else:
        msg = "क्षमा करें, तकनीकी समस्या आई है। कृपया पुनः प्रयास करें।"

    return JSONResponse(
        status_code=200,  # Return 200 so frontend doesn't error-handle
        content={
            "success": False,
            "transcript": "",
            "response": msg,
            "audio_b64": "",
            "mime_type": "audio/mpeg",
            "gis_data": {},
            "pipeline_status": {"error": error_detail},
        },
    )


def get_fallback_text(lang: str) -> str:
    if lang == "MAR":
        return "आपला प्रश्न मला समजला. माझ्याकडे सध्या पूर्ण माहिती नाही, पण आपल्या जवळच्या कृषी केंद्राशी संपर्क साधण्याची शिफारस करतो."
    return "आपका प्रश्न समझ आया। कृपया जिला कृषि कार्यालय से संपर्क करें।"
