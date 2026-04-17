"""
gis_service.py
==============
GIS Simulation Layer — the intelligence core of ShetMitra AI.

Simulates satellite + geospatial data using real-world patterns.
Designed to be swapped with live APIs (Sentinel, IBM EIS, etc.) later.
"""

import random
import datetime
from functools import lru_cache
from typing import Optional
from backend.utils.mock_data import (
    DISTRICT_SOIL_MAP,
    CROPS,
    MANDI_NETWORK,
    CROP_BASE_PRICES,
    SEASONAL_RAINFALL_MM,
    SEASONAL_TEMP_C,
    NDVI_CURVES,
    INTENT_KEYWORDS,
    SCHEMES,
)


# ---------------------------------------------------------------------------
# HELPERS
# ---------------------------------------------------------------------------

def _normalize_location(location: str) -> str:
    """Normalize location string to match our district keys."""
    loc = location.lower().strip()
    # Remove common suffixes
    for suffix in [" district", " city", " town", " tehsil", " taluka"]:
        loc = loc.replace(suffix, "")
    return loc.strip()


def _get_region_type(location: str) -> str:
    """Determine broad region for weather/NDVI patterns."""
    loc = _normalize_location(location)
    north_india = ["lucknow", "kanpur", "varanasi", "agra", "meerut", "ludhiana",
                   "amritsar", "jalandhar", "ambala", "hisar", "rohtak", "allahabad", "gorakhpur"]
    south_india = ["hyderabad", "warangal", "nizamabad", "karimnagar", "guntur",
                   "krishna", "bangalore", "mysore", "hubli", "dharwad", "bijapur"]
    if loc in north_india:
        return "north_india"
    if loc in south_india:
        return "south_india"
    return "maharashtra"


def _get_ndvi_region(soil_type: str) -> str:
    """Map soil type to NDVI curve type."""
    if "laterite" in soil_type or "red" in soil_type:
        return "perennial_region"
    if "alluvial" in soil_type:
        return "rabi_region"
    return "kharif_region"  # black soil, sandy soil → kharif dominant


# ---------------------------------------------------------------------------
# CORE GIS FUNCTIONS
# ---------------------------------------------------------------------------

@lru_cache(maxsize=128)
def get_soil_type(location: str) -> dict:
    """
    Returns soil type and crop recommendations for a given location.
    Cached for performance.
    """
    loc = _normalize_location(location)
    soil = DISTRICT_SOIL_MAP.get(loc, DISTRICT_SOIL_MAP["default"])
    crops_info = CROPS.get(soil, CROPS["alluvial soil"])

    return {
        "location": location,
        "soil_type": soil,
        "recommended_crops": crops_info,
        "fertility": _get_fertility_rating(soil),
        "irrigation_need": _get_irrigation_need(soil),
    }


def _get_fertility_rating(soil: str) -> str:
    ratings = {
        "black soil": "high",
        "alluvial soil": "very high",
        "red soil": "medium",
        "red and laterite soil": "medium-low",
        "laterite soil": "low",
        "sandy soil": "low",
        "red and yellow soil": "medium",
    }
    return ratings.get(soil, "medium")


def _get_irrigation_need(soil: str) -> str:
    needs = {
        "black soil": "moderate (good water retention)",
        "alluvial soil": "moderate to high",
        "red soil": "high (low water retention)",
        "red and laterite soil": "high",
        "laterite soil": "high",
        "sandy soil": "very high (drip irrigation recommended)",
        "red and yellow soil": "moderate to high",
    }
    return needs.get(soil, "moderate")


def get_weather_forecast(location: str, days_ahead: int = 7) -> dict:
    """
    Returns simulated weather forecast using seasonal patterns.
    """
    now = datetime.datetime.now()
    month = now.month
    region = _get_region_type(location)

    rainfall_curve = SEASONAL_RAINFALL_MM[region]
    temp_curve = SEASONAL_TEMP_C[region]

    base_rain = rainfall_curve[month]
    base_temp = temp_curve[month]

    # Add realistic day-to-day variation
    daily_variation = random.uniform(-0.15, 0.15)
    forecasted_rain = max(0, round(base_rain * (1 + daily_variation), 1))
    forecasted_temp = round(base_temp + random.uniform(-2, 2), 1)

    # Determine season
    if month in [6, 7, 8, 9]:
        season = "खरीप (Kharif/Monsoon)"
    elif month in [10, 11, 12, 1, 2, 3]:
        season = "रबी (Rabi/Winter)"
    else:
        season = "उन्हाळा (Summer)"

    # Rain risk assessment
    if forecasted_rain > 100:
        rain_risk = "जास्त पाऊस (Heavy rain expected)"
        spray_advice = "फवारणी टाळा (Avoid spraying)"
    elif forecasted_rain > 40:
        rain_risk = "मध्यम पाऊस (Moderate rain)"
        spray_advice = "पाऊस थांबल्यावर फवारणी करा"
    elif forecasted_rain < 10:
        rain_risk = "कमी पाऊस (Low rainfall)"
        spray_advice = "फवारणीसाठी योग्य वेळ"
    else:
        rain_risk = "सामान्य पाऊस (Normal rainfall)"
        spray_advice = "सकाळी फवारणी करा"

    return {
        "location": location,
        "month": now.strftime("%B"),
        "season": season,
        "rainfall_mm": forecasted_rain,
        "temperature_c": forecasted_temp,
        "humidity_pct": min(95, round(40 + (forecasted_rain / 3), 1)),
        "rain_risk": rain_risk,
        "spray_advice": spray_advice,
        "forecast_days": days_ahead,
        "wind_kmh": round(random.uniform(8, 25), 1),
    }


def get_ndvi_trend(location: str) -> dict:
    """
    Returns simulated NDVI (Normalized Difference Vegetation Index) data.
    NDVI: 0.0 = bare soil, 1.0 = dense healthy vegetation.
    """
    now = datetime.datetime.now()
    month = now.month
    prev_month = 12 if month == 1 else month - 1
    next_month = 1 if month == 12 else month + 1

    soil_info = get_soil_type(location)
    ndvi_region = _get_ndvi_region(soil_info["soil_type"])
    curve = NDVI_CURVES[ndvi_region]

    current = curve[month]
    previous = curve[prev_month]
    next_val = curve[next_month]

    # Add slight random variation
    noise = random.uniform(-0.05, 0.05)
    current_ndvi = round(max(0.1, min(0.95, current + noise)), 2)

    # Determine trend
    delta = current - previous
    if delta > 0.05:
        trend = "rising"
        trend_mar = "वाढत आहे"
        interpretation = "Crops are growing well. Good vegetation cover detected."
    elif delta < -0.05:
        trend = "falling"
        trend_mar = "कमी होत आहे"
        interpretation = "Vegetation declining. Check irrigation and crop health."
    else:
        trend = "stable"
        trend_mar = "स्थिर"
        interpretation = "Vegetation index stable. Monitor for changes."

    # Health rating
    if current_ndvi > 0.7:
        health = "excellent"
        health_mar = "उत्कृष्ट"
    elif current_ndvi > 0.5:
        health = "good"
        health_mar = "चांगले"
    elif current_ndvi > 0.3:
        health = "fair"
        health_mar = "ठीक"
    else:
        health = "poor"
        health_mar = "कमकुवत"

    return {
        "location": location,
        "value": current_ndvi,
        "trend": trend,
        "trend_marathi": trend_mar,
        "health": health,
        "health_marathi": health_mar,
        "interpretation": interpretation,
        "previous_month_ndvi": round(previous, 2),
        "projected_next_month": round(next_val, 2),
        "data_source": "Simulated (Sentinel-2 pattern model)",
        "last_updated": datetime.datetime.now().strftime("%Y-%m-%d"),
    }


def get_mandi_prices(crop: str, location: str) -> list:
    """
    Returns simulated mandi prices for a crop at nearby markets.
    """
    loc = _normalize_location(location)
    crop_key = crop.lower().strip()

    # Find base price
    price_data = None
    for key, val in CROP_BASE_PRICES.items():
        if key in crop_key or crop_key in key:
            price_data = val
            break

    if not price_data:
        price_data = {"base": 3000, "min": 2000, "max": 5000}

    # Get mandi network
    mandis = MANDI_NETWORK.get(loc, MANDI_NETWORK["default"])

    results = []
    for i, mandi in enumerate(mandis):
        # Price varies slightly by distance and random market condition
        distance_factor = 1 + (mandi["distance_km"] / 1000)  # farther = slightly higher
        seasonal_factor = _get_seasonal_price_factor()
        random_factor = random.uniform(0.95, 1.05)

        price = int(price_data["base"] * distance_factor * seasonal_factor * random_factor)
        price = max(price_data["min"], min(price_data["max"], price))

        # Trend
        trend_rand = random.random()
        if trend_rand > 0.6:
            price_trend = "वाढत आहे (Rising) ↑"
            trend_type = "rising"
        elif trend_rand < 0.3:
            price_trend = "घसरत आहे (Falling) ↓"
            trend_type = "falling"
        else:
            price_trend = "स्थिर (Stable) ➡"
            trend_type = "stable"

        results.append({
            "mandi_name": mandi["name"],
            "distance_km": mandi["distance_km"],
            "price": price,
            "price_trend": price_trend,
            "trend_type": trend_type,
            "unit": price_data.get("unit", "per quintal"),
            "arrival_qty_tons": random.randint(50, 800),
        })

    return results


def _get_seasonal_price_factor() -> float:
    """Price factor based on season — supply/demand simulation."""
    month = datetime.datetime.now().month
    # Post-harvest: prices low (Oct-Dec for kharif)
    if month in [10, 11, 12]:
        return random.uniform(0.88, 0.96)
    # Pre-harvest / lean season: prices high (Jul-Sep, Mar-May)
    elif month in [3, 4, 5, 7, 8, 9]:
        return random.uniform(1.05, 1.18)
    else:
        return random.uniform(0.97, 1.03)


# ---------------------------------------------------------------------------
# INTENT DETECTION + SMART CONTEXT BUILDER
# ---------------------------------------------------------------------------

def detect_intent(user_text: str) -> list:
    """Detect what the farmer is asking about."""
    text_lower = user_text.lower()
    detected = []

    for intent, keywords in INTENT_KEYWORDS.items():
        if any(kw.lower() in text_lower for kw in keywords):
            detected.append(intent)

    return detected if detected else ["general"]


def extract_crop_from_text(user_text: str) -> Optional[str]:
    """Try to extract a crop name from the user's query."""
    text_lower = user_text.lower()
    crop_names = list(CROP_BASE_PRICES.keys())

    # Also check Marathi/Hindi crop names
    marathi_map = {
        "सोयाबीन": "soybean",
        "कापूस": "cotton",
        "कांदा": "onion",
        "गहू": "wheat",
        "तूर": "tur dal",
        "हरभरा": "gram",
        "ज्वारी": "jowar",
        "मका": "maize",
        "ऊस": "sugarcane",
        "टोमॅटो": "tomato",
        "बटाटा": "potato",
        "लसूण": "garlic",
        "सूर्यफूल": "sunflower",
        "मोहरी": "mustard",
        "भुईमूग": "groundnut",
    }

    for mar_name, eng_name in marathi_map.items():
        if mar_name in user_text:
            return eng_name

    for crop in crop_names:
        if crop in text_lower:
            return crop

    return None


def build_context(user_text: str, location: str = "Nagpur") -> dict:
    """
    Smart context builder — detects intent and pulls relevant GIS data.
    This is the core intelligence routing layer.
    """
    intents = detect_intent(user_text)
    queried_crop = extract_crop_from_text(user_text)

    context = {
        "location": location,
        "intents": intents,
        "queried_crop": queried_crop,
    }

    # Always get soil — it's fundamental
    soil_data = get_soil_type(location)
    context.update({
        "soil_type": soil_data["soil_type"],
        "recommended_crops": soil_data["recommended_crops"],
        "irrigation_need": soil_data["irrigation_need"],
    })

    # Intent-based data fetching
    if any(i in intents for i in ["price", "crop", "general"]):
        crop_to_query = queried_crop or (soil_data["recommended_crops"]["primary"][0]
                                         if soil_data["recommended_crops"]["primary"] else "soybean")
        context["mandi_prices"] = get_mandi_prices(crop_to_query, location)
        context["queried_crop"] = crop_to_query

    if any(i in intents for i in ["weather", "crop", "pest", "general", "water"]):
        context["weather"] = get_weather_forecast(location)

    if any(i in intents for i in ["ndvi", "crop", "general"]):
        context["ndvi"] = get_ndvi_trend(location)

    if "scheme" in intents:
        context["schemes"] = SCHEMES[:3]

    return context


def get_all_market_data(location: str = "Nagpur") -> list:
    """
    Returns market data for all major crops — used by the market tab.
    """
    major_crops = ["soybean", "cotton", "onion", "wheat", "tur dal", "gram"]
    results = []
    for crop in major_crops:
        prices = get_mandi_prices(crop, location)
        if prices:
            results.append({
                "crop": crop,
                "crop_mar": _eng_to_marathi(crop),
                "best_price": prices[0]["price"],
                "trend_type": prices[0]["trend_type"],
                "mandi": prices[0]["mandi_name"],
                "all_mandis": prices,
            })
    return results


def _eng_to_marathi(crop: str) -> str:
    mapping = {
        "soybean": "सोयाबीन",
        "cotton": "कापूस",
        "onion": "कांदा",
        "wheat": "गहू",
        "tur dal": "तूर डाळ",
        "gram": "हरभरा",
        "groundnut": "भुईमूग",
        "maize": "मका",
        "rice": "तांदूळ",
        "sugarcane": "ऊस",
        "tomato": "टोमॅटो",
        "potato": "बटाटा",
        "jowar": "ज्वारी",
    }
    return mapping.get(crop, crop)
