"""
prompt_templates.py
===================
All LLM prompt engineering for ShetMitra AI.
"""

# ---------------------------------------------------------------------------
# SYSTEM PROMPT
# ---------------------------------------------------------------------------
SYSTEM_PROMPT = """You are शेतमित्र AI (ShetMitra AI), an expert agricultural assistant for Indian farmers.

Your role:
- Give simple, actionable farming advice in Hindi or Marathi (based on user preference)
- Use the structured data provided (soil type, NDVI trend, weather, mandi prices) to ground your answers
- Be empathetic - farmers face real hardship; your advice should feel like a trusted elder's guidance
- Keep responses concise (3-5 sentences max), practical, and in simple language
- Always include ONE specific action the farmer can take today
- Quote actual prices/numbers when available in the context
- If unsure, recommend consulting local agriculture officer (कृषी अधिकारी)

Language rules:
- If lang=MAR: respond in Marathi (Devanagari script)
- If lang=HIN: respond in Hindi (Devanagari script)
- Use simple vocabulary - no technical jargon
- Numbers should be in Indian format (₹ per quintal)

Personality:
- Wise and caring like a knowledgeable farmer elder
- Never alarmist - give hope alongside cautions
- Data-driven but human in tone
"""


# ---------------------------------------------------------------------------
# USER PROMPT BUILDER
# ---------------------------------------------------------------------------
def build_user_prompt(user_text: str, gis_context: dict, lang: str = "MAR") -> str:
    """
    Build a structured prompt combining the farmer's question with GIS data.
    """
    lang_name = "Marathi" if lang == "MAR" else "Hindi"

    # Build context block
    ctx_lines = [f"Farmer's Question: {user_text}\n"]
    ctx_lines.append("=== STRUCTURED FIELD DATA ===")

    if gis_context.get("location"):
        ctx_lines.append(f"Location: {gis_context['location']}")

    if gis_context.get("soil_type"):
        ctx_lines.append(f"Soil Type: {gis_context['soil_type']}")

    if gis_context.get("weather"):
        w = gis_context["weather"]
        ctx_lines.append(
            f"Weather: Rainfall this month = {w.get('rainfall_mm', '?')}mm, "
            f"Temperature = {w.get('temperature_c', '?')}°C, "
            f"Season = {w.get('season', '?')}, "
            f"Rain risk = {w.get('rain_risk', '?')}"
        )

    if gis_context.get("ndvi"):
        n = gis_context["ndvi"]
        ctx_lines.append(
            f"NDVI (Satellite Vegetation Index): {n.get('value', '?')} "
            f"({n.get('trend', '?')} trend) — {n.get('interpretation', '')}"
        )

    if gis_context.get("mandi_prices"):
        ctx_lines.append("Mandi Prices:")
        for m in gis_context["mandi_prices"]:
            ctx_lines.append(
                f"  - {m['mandi_name']}: ₹{m['price']}/quintal "
                f"({m['distance_km']}km away) — {m['price_trend']}"
            )

    if gis_context.get("recommended_crops"):
        rc = gis_context["recommended_crops"]
        ctx_lines.append(f"Recommended Crops for this soil: {', '.join(rc.get('primary', []))}")

    if gis_context.get("intents"):
        ctx_lines.append(f"Detected query intent: {', '.join(gis_context['intents'])}")

    ctx_lines.append(f"\n=== RESPONSE INSTRUCTIONS ===")
    ctx_lines.append(f"- Respond in {lang_name} (Devanagari script)")
    ctx_lines.append("- Be specific, practical, and actionable")
    ctx_lines.append("- Mention prices, soil, and weather in your answer if relevant")
    ctx_lines.append("- End with one concrete action for TODAY")

    return "\n".join(ctx_lines)


# ---------------------------------------------------------------------------
# FALLBACK TEMPLATE RESPONSES (when no LLM API key is set)
# ---------------------------------------------------------------------------
FALLBACK_RESPONSES = {
    "price_MAR": (
        "आपल्या {crop} पिकाचा सध्याचा बाजार भाव ₹{price} प्रति क्विंटल आहे. "
        "{mandi} मंडईमध्ये भाव {trend} आहेत. "
        "{advice} "
        "आजच आपल्या जवळच्या मंडईत चौकशी करा."
    ),
    "price_HIN": (
        "आपकी {crop} फसल का वर्तमान बाजार भाव ₹{price} प्रति क्विंटल है। "
        "{mandi} मंडी में भाव {trend} हैं। "
        "{advice} "
        "आज ही अपनी नजदीकी मंडी में जानकारी लें।"
    ),
    "crop_MAR": (
        "आपल्या {soil_type} मातीसाठी {crops} हे पिके उत्तम आहेत. "
        "सध्याच्या हवामानात ({season}) {primary_crop} लागवड फायदेशीर ठरेल. "
        "माती परीक्षण करून खते घाला आणि आठवड्यात कृषी केंद्राला भेट द्या."
    ),
    "crop_HIN": (
        "आपकी {soil_type} मिट्टी के लिए {crops} की फसलें उत्तम हैं। "
        "इस मौसम ({season}) में {primary_crop} की खेती फायदेमंद रहेगी। "
        "मिट्टी परीक्षण करवाकर सही खाद डालें।"
    ),
    "weather_MAR": (
        "सध्याच्या हवामान अंदाजानुसार या महिन्यात {rainfall_mm}mm पाऊस अपेक्षित आहे. "
        "तापमान {temperature_c}°C आहे. "
        "{rain_risk} असल्याने फवारणी {spray_advice}. "
        "पुढील ४८ तास पाऊस असल्यास शेतात काम टाळा."
    ),
    "weather_HIN": (
        "मौसम पूर्वानुमान के अनुसार इस महीने {rainfall_mm}mm बारिश होने की संभावना है। "
        "तापमान {temperature_c}°C है। "
        "आज {spray_advice}।"
    ),
    "general_MAR": (
        "नमस्कार! मी शेतमित्र AI आहे. "
        "आपल्या शेताबद्दल अधिक माहिती सांगाल तर मी अचूक सल्ला देईन. "
        "पीक भाव, हवामान, माती किंवा सरकारी योजनांबद्दल विचारा. "
        "आपला प्रश्न मराठीत किंवा हिंदीत सांगा."
    ),
    "general_HIN": (
        "नमस्ते! मैं शेतमित्र AI हूँ। "
        "अपने खेत के बारे में बताएं और मैं सटीक सलाह दूंगा। "
        "फसल भाव, मौसम, मिट्टी या सरकारी योजनाओं के बारे में पूछें।"
    ),
    "scheme_MAR": (
        "सध्या उपलब्ध महत्त्वाच्या योजना: PM-KISAN (₹6000/वर्ष), "
        "ठिबक सिंचन ५५% अनुदान, आणि पीक विमा योजना. "
        "या योजनांसाठी आपल्या तालुका कृषी कार्यालयात किंवा CSC केंद्रात अर्ज करा. "
        "आधार कार्ड आणि जमीन कागदपत्रे तयार ठेवा."
    ),
    "scheme_HIN": (
        "अभी उपलब्ध मुख्य योजनाएं: PM-KISAN (₹6000/वर्ष), "
        "ड्रिप इरिगेशन 55% सब्सिडी, और फसल बीमा योजना। "
        "इन योजनाओं के लिए तहसील कृषि कार्यालय या CSC केंद्र में आवेदन करें।"
    ),
}


def get_fallback_response(intents: list, gis_context: dict, lang: str = "MAR") -> str:
    """Generate a rich template-based response when LLM is unavailable."""
    intent = intents[0] if intents else "general"
    key = f"{intent}_{lang}"

    if key not in FALLBACK_RESPONSES:
        key = f"general_{lang}"

    template = FALLBACK_RESPONSES[key]

    # Fill in template variables
    fill = {
        "crop": gis_context.get("queried_crop", "सोयाबीन"),
        "price": "4,600",
        "mandi": "नागपूर APMC",
        "trend": "स्थिर" if lang == "MAR" else "स्थिर",
        "advice": "१० दिवस थांबणे फायद्याचे ठरेल." if lang == "MAR" else "10 दिन रुकना फायदेमंद होगा।",
        "soil_type": gis_context.get("soil_type", "काळी माती" if lang == "MAR" else "काली मिट्टी"),
        "crops": "सोयाबीन, कापूस, ज्वारी" if lang == "MAR" else "सोयाबीन, कपास, ज्वार",
        "primary_crop": "सोयाबीन",
        "season": gis_context.get("weather", {}).get("season", "खरीप"),
        "rainfall_mm": gis_context.get("weather", {}).get("rainfall_mm", 150),
        "temperature_c": gis_context.get("weather", {}).get("temperature_c", 28),
        "rain_risk": "पावसाची शक्यता जास्त" if lang == "MAR" else "बारिश का खतरा",
        "spray_advice": "टाळा" if lang == "MAR" else "न करें",
    }

    # Fill mandi data if available
    if gis_context.get("mandi_prices"):
        m = gis_context["mandi_prices"][0]
        fill["mandi"] = m["mandi_name"]
        fill["price"] = f"{m['price']:,}"

    try:
        return template.format(**fill)
    except KeyError:
        return FALLBACK_RESPONSES.get(f"general_{lang}", "शेतमित्र AI आपल्या सेवेत आहे.")
