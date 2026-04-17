"""
chat.py — /chat route
==================================
Handles text-based queries + market data endpoint.
"""

import logging
from fastapi import APIRouter
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from typing import Optional

from backend.services.tts_service import generate_speech
from backend.services.llm_service import generate_response
from backend.services.gis_service import build_context, get_all_market_data

logger = logging.getLogger(__name__)

router = APIRouter()


# ---------------------------------------------------------------------------
# SCHEMAS
# ---------------------------------------------------------------------------

class ChatRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=1000,
                      description="Farmer's query in Hindi/Marathi/English")
    lang: str = Field(default="MAR", description="'MAR' for Marathi, 'HIN' for Hindi")
    location: str = Field(default="Nagpur", description="District/city name")
    include_audio: bool = Field(default=True, description="Whether to generate TTS audio")


# ---------------------------------------------------------------------------
# ROUTES
# ---------------------------------------------------------------------------

@router.post("/chat")
async def chat_query(req: ChatRequest):
    """
    Text chat pipeline: text → GIS context → LLM → TTS response.

    Returns:
        - response: AI-generated advice text
        - audio_b64: base64 MP3 (if include_audio=True)
        - gis_data: structured data used for the response
    """
    try:
        logger.info(f"Chat request: '{req.text[:60]}' | lang={req.lang} | loc={req.location}")

        # ── STEP 1: Build GIS Context ──────────────────────────────────────
        gis_context = build_context(req.text, req.location)

        # ── STEP 2: Generate LLM Response ─────────────────────────────────
        llm_result = generate_response(req.text, gis_context, req.lang)
        ai_response = llm_result.get("response", _default_response(req.lang))

        # ── STEP 3: Generate TTS (optional) ──────────────────────────────
        audio_b64 = ""
        mime_type = "audio/mpeg"
        duration_s = 0

        if req.include_audio:
            tts_result = generate_speech(ai_response, req.lang)
            audio_b64 = tts_result.get("audio_b64", "")
            mime_type = tts_result.get("mime_type", "audio/mpeg")
            duration_s = tts_result.get("duration_estimate_s", 0)

        # ── STEP 4: Return Response ───────────────────────────────────────
        return JSONResponse(content={
            "success": True,
            "query": req.text,
            "response": ai_response,
            "audio_b64": audio_b64,
            "mime_type": mime_type,
            "duration_s": duration_s,
            "gis_data": {
                "location": gis_context.get("location"),
                "soil_type": gis_context.get("soil_type"),
                "weather": gis_context.get("weather"),
                "ndvi": gis_context.get("ndvi"),
                "mandi_prices": gis_context.get("mandi_prices", [])[:3],
                "recommended_crops": gis_context.get("recommended_crops"),
                "intents": gis_context.get("intents", []),
            },
            "metadata": {
                "llm_source": llm_result.get("source"),
                "intents": gis_context.get("intents", []),
            },
        })

    except Exception as e:
        logger.exception(f"Chat pipeline error: {e}")
        return JSONResponse(
            status_code=200,
            content={
                "success": False,
                "query": req.text,
                "response": _default_response(req.lang),
                "audio_b64": "",
                "mime_type": "audio/mpeg",
                "gis_data": {},
                "error": str(e),
            },
        )


@router.get("/market")
async def get_market_data(location: str = "Nagpur"):
    """
    Returns simulated live mandi prices for major crops.
    Used by the Market tab in the frontend.
    """
    try:
        market_data = get_all_market_data(location)
        return JSONResponse(content={
            "success": True,
            "location": location,
            "market_data": market_data,
            "note": "Prices are AI-simulated based on real seasonal patterns",
        })
    except Exception as e:
        logger.exception(f"Market data error: {e}")
        return JSONResponse(
            status_code=200,
            content={
                "success": False,
                "location": location,
                "market_data": [],
                "error": str(e),
            },
        )


@router.get("/weather")
async def get_weather(location: str = "Nagpur"):
    """Quick weather endpoint."""
    from backend.services.gis_service import get_weather_forecast
    try:
        return JSONResponse(content=get_weather_forecast(location))
    except Exception as e:
        return JSONResponse(status_code=500, content={"error": str(e)})


@router.get("/schemes")
async def get_schemes():
    """Returns available government schemes."""
    from backend.utils.mock_data import SCHEMES
    return JSONResponse(content={"success": True, "schemes": SCHEMES})


def _default_response(lang: str) -> str:
    if lang == "MAR":
        return "आपला प्रश्न प्राप्त झाला. कृपया थोड्या वेळाने पुन्हा प्रयत्न करा."
    return "आपका प्रश्न मिल गया। कृपया थोड़ी देर बाद पुनः प्रयास करें।"
