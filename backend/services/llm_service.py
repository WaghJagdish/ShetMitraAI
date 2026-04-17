"""
llm_service.py
==============
LLM integration for ShetMitra AI.
Primary: Google Gemini 1.5 Flash
Fallback: Rich template-based responses (no API key needed)
"""

import os
import logging
from typing import Optional

from backend.utils.prompt_templates import (
    SYSTEM_PROMPT,
    build_user_prompt,
    get_fallback_response,
)

logger = logging.getLogger(__name__)

# Cache Gemini client
_gemini_client = None
_gemini_available = None


def _init_gemini():
    """Initialize Gemini client lazily."""
    global _gemini_client, _gemini_available

    if _gemini_available is not None:
        return _gemini_available

    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        logger.warning("⚠️  GEMINI_API_KEY not set. Using template fallback responses.")
        _gemini_available = False
        return False

    try:
        import google.generativeai as genai
        genai.configure(api_key=api_key)

        _gemini_client = genai.GenerativeModel(
            model_name="gemini-1.5-flash",
            system_instruction=SYSTEM_PROMPT,
            generation_config={
                "temperature": 0.7,
                "top_p": 0.9,
                "top_k": 40,
                "max_output_tokens": 400,
                "response_mime_type": "text/plain",
            },
        )

        logger.info("✅ Gemini 1.5 Flash initialized")
        _gemini_available = True
        return True

    except ImportError:
        logger.warning("⚠️  google-generativeai not installed. Using template fallback.")
        _gemini_available = False
        return False
    except Exception as e:
        logger.error(f"❌ Gemini init failed: {e}")
        _gemini_available = False
        return False


def generate_response(
    user_text: str,
    gis_context: dict,
    lang: str = "MAR",
) -> dict:
    """
    Generate AI response using Gemini LLM or fallback templates.

    Args:
        user_text: The farmer's query (in Hindi/Marathi)
        gis_context: Structured GIS data from gis_service.build_context()
        lang: 'MAR' for Marathi response, 'HIN' for Hindi

    Returns:
        dict with response text and metadata
    """
    gemini_ready = _init_gemini()

    if gemini_ready and _gemini_client:
        return _generate_with_gemini(user_text, gis_context, lang)
    else:
        return _generate_with_fallback(user_text, gis_context, lang)


def _generate_with_gemini(user_text: str, gis_context: dict, lang: str) -> dict:
    """Generate response using Gemini API."""
    try:
        user_prompt = build_user_prompt(user_text, gis_context, lang)

        response = _gemini_client.generate_content(user_prompt)
        response_text = response.text.strip()

        if not response_text:
            raise ValueError("Empty response from Gemini")

        logger.info(f"✅ Gemini response: '{response_text[:60]}...'")

        return {
            "response": response_text,
            "source": "gemini-1.5-flash",
            "is_mock": False,
            "tokens_used": _estimate_tokens(user_prompt + response_text),
        }

    except Exception as e:
        logger.error(f"❌ Gemini generation failed: {e}. Using fallback.")
        return _generate_with_fallback(user_text, gis_context, lang, error=str(e))


def _generate_with_fallback(
    user_text: str,
    gis_context: dict,
    lang: str,
    error: str = None,
) -> dict:
    """Generate a rich template-based response without an LLM."""
    intents = gis_context.get("intents", ["general"])

    response_text = get_fallback_response(intents, gis_context, lang)

    # Enrich with actual GIS data if available
    response_text = _enrich_fallback_response(response_text, gis_context, lang)

    return {
        "response": response_text,
        "source": "template_fallback",
        "is_mock": True,
        "error": error,
        "intents": intents,
    }


def _enrich_fallback_response(text: str, gis_context: dict, lang: str) -> str:
    """
    Dynamically enrich fallback response with real GIS values.
    Makes even template responses feel data-driven.
    """
    enrichments = []

    # Add weather context
    weather = gis_context.get("weather")
    if weather:
        if lang == "MAR":
            enrichments.append(
                f"📡 हवामान अपडेट: {weather['season']} — {weather['rainfall_mm']}mm पाऊस, "
                f"{weather['temperature_c']}°C तापमान."
            )
        else:
            enrichments.append(
                f"📡 मौसम अपडेट: {weather['season']} — {weather['rainfall_mm']}mm बारिश, "
                f"{weather['temperature_c']}°C तापमान."
            )

    # Add NDVI context
    ndvi = gis_context.get("ndvi")
    if ndvi:
        if lang == "MAR":
            enrichments.append(
                f"🛰️ उपग्रह डेटा: NDVI {ndvi['value']} ({ndvi['trend_marathi']}) — "
                f"पिकांचे आरोग्य: {ndvi['health_marathi']}."
            )
        else:
            enrichments.append(
                f"🛰️ सैटेलाइट डेटा: NDVI {ndvi['value']} ({ndvi['trend_marathi']}) — "
                f"फसल स्वास्थ्य: {ndvi['health_marathi']}."
            )

    # Add best mandi price
    mandis = gis_context.get("mandi_prices")
    if mandis:
        best = max(mandis, key=lambda m: m["price"])
        crop = gis_context.get("queried_crop", "पीक")
        if lang == "MAR":
            enrichments.append(
                f"💰 सर्वोत्तम भाव: {best['mandi_name']} मंडईत ₹{best['price']:,}/क्विंटल."
            )
        else:
            enrichments.append(
                f"💰 सबसे अच्छा भाव: {best['mandi_name']} में ₹{best['price']:,}/क्विंटल."
            )

    if enrichments:
        return text + "\n\n" + "\n".join(enrichments)
    return text


def _estimate_tokens(text: str) -> int:
    """Rough token estimate (4 chars ≈ 1 token)."""
    return len(text) // 4


def get_llm_status() -> dict:
    """Health check for LLM service."""
    gemini_ready = _init_gemini()
    return {
        "service": "LLM (Language Model)",
        "model": "gemini-1.5-flash",
        "available": gemini_ready,
        "api_key_configured": bool(os.getenv("GEMINI_API_KEY")),
        "fallback_mode": not gemini_ready,
        "status": "ready" if gemini_ready else "template_fallback",
    }
