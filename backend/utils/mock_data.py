"""
mock_data.py
============
Static reference data powering the GIS simulation layer.
All prices, soil types, and seasonal patterns are based on
real-world Indian agricultural data patterns.
"""

# ---------------------------------------------------------------------------
# DISTRICT → SOIL TYPE MAPPING (Maharashtra + surrounding states)
# ---------------------------------------------------------------------------
DISTRICT_SOIL_MAP = {
    # Maharashtra - Vidarbha
    "nagpur": "black soil",
    "wardha": "black soil",
    "yavatmal": "black soil",
    "amravati": "black soil",
    "akola": "black soil",
    "washim": "black soil",
    "buldhana": "black soil",
    "chandrapur": "black soil",
    "gadchiroli": "red soil",
    "gondia": "alluvial soil",
    "bhandara": "alluvial soil",

    # Maharashtra - Marathwada
    "aurangabad": "black soil",
    "latur": "black soil",
    "osmanabad": "black soil",
    "nanded": "black soil",
    "hingoli": "black soil",
    "parbhani": "black soil",
    "jalna": "black soil",
    "beed": "black soil",

    # Maharashtra - Western Maharashtra
    "pune": "red and laterite soil",
    "satara": "red and laterite soil",
    "sangli": "black soil",
    "solapur": "black soil",
    "kolhapur": "red and laterite soil",

    # Maharashtra - Konkan
    "raigad": "laterite soil",
    "ratnagiri": "laterite soil",
    "sindhudurg": "laterite soil",
    "thane": "laterite soil",
    "mumbai": "alluvial soil",

    # Maharashtra - Nashik Division
    "nashik": "alluvial soil",
    "ahmednagar": "black soil",
    "dhule": "alluvial soil",
    "nandurbar": "alluvial soil",
    "jalgaon": "alluvial soil",

    # Uttar Pradesh
    "lucknow": "alluvial soil",
    "kanpur": "alluvial soil",
    "varanasi": "alluvial soil",
    "agra": "alluvial soil",
    "mathura": "alluvial soil",
    "meerut": "alluvial soil",
    "allahabad": "alluvial soil",
    "gorakhpur": "alluvial soil",

    # Punjab & Haryana
    "ludhiana": "alluvial soil",
    "amritsar": "alluvial soil",
    "jalandhar": "alluvial soil",
    "ambala": "alluvial soil",
    "hisar": "alluvial soil",
    "rohtak": "alluvial soil",

    # Rajasthan
    "jaipur": "sandy soil",
    "jodhpur": "sandy soil",
    "bikaner": "sandy soil",
    "kota": "black soil",
    "alwar": "alluvial soil",

    # Madhya Pradesh
    "bhopal": "black soil",
    "indore": "black soil",
    "gwalior": "black soil",
    "jabalpur": "red and yellow soil",
    "ujjain": "black soil",

    # Andhra Pradesh / Telangana
    "hyderabad": "red soil",
    "warangal": "red soil",
    "nizamabad": "black soil",
    "karimnagar": "red soil",
    "guntur": "alluvial soil",
    "krishna": "alluvial soil",

    # Karnataka
    "bangalore": "red and laterite soil",
    "mysore": "red soil",
    "hubli": "black soil",
    "dharwad": "black soil",
    "bijapur": "black soil",

    # Generic fallback
    "default": "alluvial soil",
}

# ---------------------------------------------------------------------------
# CROP DATABASE
# ---------------------------------------------------------------------------
CROPS = {
    "black soil": {
        "primary": ["cotton", "soybean", "jowar", "wheat", "sunflower"],
        "secondary": ["onion", "gram", "groundnut"],
        "avoid": ["rice", "sugarcane in dry areas"],
    },
    "alluvial soil": {
        "primary": ["wheat", "rice", "sugarcane", "maize", "potato"],
        "secondary": ["mustard", "pulses", "vegetables"],
        "avoid": ["cotton in waterlogged areas"],
    },
    "red soil": {
        "primary": ["groundnut", "millets", "jowar", "cotton", "pulses"],
        "secondary": ["tobacco", "soybean", "sunflower"],
        "avoid": ["rice without irrigation"],
    },
    "red and laterite soil": {
        "primary": ["groundnut", "millets", "jowar", "cotton"],
        "secondary": ["cashew", "pineapple", "vegetables"],
        "avoid": ["wheat"],
    },
    "laterite soil": {
        "primary": ["cashew", "coconut", "rubber", "arecanut"],
        "secondary": ["mango", "jackfruit", "vegetables"],
        "avoid": ["wheat", "cotton"],
    },
    "sandy soil": {
        "primary": ["bajra", "groundnut", "cumin", "cluster bean"],
        "secondary": ["watermelon", "sesame"],
        "avoid": ["rice", "sugarcane"],
    },
    "red and yellow soil": {
        "primary": ["soybean", "groundnut", "pulses", "oilseeds"],
        "secondary": ["millets", "vegetables"],
        "avoid": [],
    },
}

# ---------------------------------------------------------------------------
# MANDI NETWORK (district → nearby mandis)
# ---------------------------------------------------------------------------
MANDI_NETWORK = {
    "nagpur": [
        {"name": "Nagpur APMC", "distance_km": 5},
        {"name": "Wardha Mandi", "distance_km": 78},
        {"name": "Amravati Mandi", "distance_km": 155},
    ],
    "nashik": [
        {"name": "Nashik APMC", "distance_km": 3},
        {"name": "Lasalgaon Mandi", "distance_km": 55},
        {"name": "Niphad Mandi", "distance_km": 42},
    ],
    "pune": [
        {"name": "Pune APMC (Gultekdi)", "distance_km": 8},
        {"name": "Satara Mandi", "distance_km": 110},
        {"name": "Ahmednagar Mandi", "distance_km": 120},
    ],
    "aurangabad": [
        {"name": "Aurangabad APMC", "distance_km": 4},
        {"name": "Jalna Mandi", "distance_km": 65},
        {"name": "Beed Mandi", "distance_km": 97},
    ],
    "latur": [
        {"name": "Latur APMC", "distance_km": 5},
        {"name": "Nanded Mandi", "distance_km": 110},
        {"name": "Osmanabad Mandi", "distance_km": 79},
    ],
    "jalgaon": [
        {"name": "Jalgaon APMC", "distance_km": 4},
        {"name": "Dhule Mandi", "distance_km": 52},
        {"name": "Bhusawal Mandi", "distance_km": 28},
    ],
    "default": [
        {"name": "Nearest District APMC", "distance_km": 12},
        {"name": "Regional Mandi", "distance_km": 55},
        {"name": "State Main Mandi", "distance_km": 120},
    ],
}

# ---------------------------------------------------------------------------
# CROP BASE PRICES (₹ per quintal) — realistic 2024-25 values
# ---------------------------------------------------------------------------
CROP_BASE_PRICES = {
    "onion":     {"base": 2800, "min": 1200, "max": 5500},
    "cotton":    {"base": 7200, "min": 6000, "max": 8500},
    "soybean":   {"base": 4600, "min": 4000, "max": 5500},
    "wheat":     {"base": 2275, "min": 2100, "max": 2800},
    "rice":      {"base": 2300, "min": 2000, "max": 3200},
    "sugarcane": {"base": 350,  "min": 300,  "max": 400, "unit": "per tonne"},
    "tur dal":   {"base": 7500, "min": 6500, "max": 9000},
    "gram":      {"base": 5440, "min": 5000, "max": 6500},
    "groundnut": {"base": 6000, "min": 5000, "max": 7200},
    "maize":     {"base": 2000, "min": 1700, "max": 2500},
    "jowar":     {"base": 3050, "min": 2700, "max": 3500},
    "bajra":     {"base": 2500, "min": 2200, "max": 3000},
    "tomato":    {"base": 1200, "min": 400,  "max": 4000},
    "potato":    {"base": 1500, "min": 800,  "max": 2500},
    "garlic":    {"base": 8000, "min": 3000, "max": 20000},
    "sunflower": {"base": 5800, "min": 5000, "max": 7000},
    "mustard":   {"base": 5650, "min": 5000, "max": 6500},
}

# ---------------------------------------------------------------------------
# SEASONAL WEATHER PATTERNS (month → region patterns)
# ---------------------------------------------------------------------------
# Months: 1=Jan, 2=Feb, ..., 12=Dec
SEASONAL_RAINFALL_MM = {
    # Maharashtra average
    "maharashtra": {
        1: 5,   2: 8,   3: 12,  4: 18,
        5: 35,  6: 180, 7: 280, 8: 270,
        9: 160, 10: 60, 11: 18, 12: 8
    },
    # North India (UP, Punjab)
    "north_india": {
        1: 25,  2: 30,  3: 18,  4: 8,
        5: 15,  6: 60,  7: 200, 8: 220,
        9: 120, 10: 30, 11: 10, 12: 15
    },
    # South India
    "south_india": {
        1: 20,  2: 15,  3: 10,  4: 30,
        5: 80,  6: 100, 7: 130, 8: 120,
        9: 140, 10: 200, 11: 150, 12: 50
    },
}

SEASONAL_TEMP_C = {
    "maharashtra": {
        1: 22, 2: 25, 3: 30, 4: 36,
        5: 38, 6: 30, 7: 26, 8: 26,
        9: 28, 10: 30, 11: 27, 12: 23
    },
    "north_india": {
        1: 12, 2: 15, 3: 22, 4: 30,
        5: 38, 6: 40, 7: 34, 8: 33,
        9: 32, 10: 28, 11: 22, 12: 15
    },
    "south_india": {
        1: 25, 2: 27, 3: 32, 4: 35,
        5: 35, 6: 30, 7: 28, 8: 28,
        9: 29, 10: 28, 11: 26, 12: 24
    },
}

# ---------------------------------------------------------------------------
# NDVI SEASONAL CURVES (0.0 = bare soil, 1.0 = dense vegetation)
# ---------------------------------------------------------------------------
NDVI_CURVES = {
    "kharif_region": {  # Soybean, cotton belt
        1: 0.20, 2: 0.18, 3: 0.20, 4: 0.22,
        5: 0.25, 6: 0.45, 7: 0.72, 8: 0.80,
        9: 0.70, 10: 0.45, 11: 0.28, 12: 0.22
    },
    "rabi_region": {    # Wheat, gram belt
        1: 0.75, 2: 0.80, 3: 0.65, 4: 0.30,
        5: 0.20, 6: 0.18, 7: 0.25, 8: 0.30,
        9: 0.35, 10: 0.45, 11: 0.60, 12: 0.72
    },
    "perennial_region": {  # Sugarcane, coconut
        1: 0.55, 2: 0.58, 3: 0.60, 4: 0.62,
        5: 0.60, 6: 0.65, 7: 0.70, 8: 0.72,
        9: 0.70, 10: 0.68, 11: 0.62, 12: 0.58
    },
}

# ---------------------------------------------------------------------------
# GOVERNMENT SCHEMES
# ---------------------------------------------------------------------------
SCHEMES = [
    {
        "id": 1,
        "name": "PM-KISAN (₹6000/year)",
        "name_mar": "पीएम-किसान (₹6000/वर्ष)",
        "deadline": "Ongoing",
        "status": "active",
        "description": "Direct income support for farmers",
        "url": "https://pmkisan.gov.in",
    },
    {
        "id": 2,
        "name": "Drip Irrigation 55% Subsidy",
        "name_mar": "ठिबक सिंचन ५५% अनुदान",
        "deadline": "30 June 2025",
        "status": "open",
        "description": "State subsidy on drip and sprinkler systems",
    },
    {
        "id": 3,
        "name": "Tractor Purchase Scheme",
        "name_mar": "ट्रॅक्टर खरेदी योजना २०२५",
        "deadline": "15 July 2025",
        "status": "open",
        "description": "40% subsidy for SC/ST/small farmers",
    },
    {
        "id": 4,
        "name": "Pradhan Mantri Fasal Bima",
        "name_mar": "प्रधानमंत्री फसल विमा योजना",
        "deadline": "Kharif: 15 July / Rabi: 15 Dec",
        "status": "active",
        "description": "Crop insurance at subsidized premium",
    },
    {
        "id": 5,
        "name": "Soil Health Card Scheme",
        "name_mar": "माती आरोग्य पत्रिका योजना",
        "deadline": "Ongoing",
        "status": "active",
        "description": "Free soil testing and nutrient recommendations",
    },
]

# ---------------------------------------------------------------------------
# INTENT KEYWORDS (for smart routing)
# ---------------------------------------------------------------------------
INTENT_KEYWORDS = {
    "price": ["भाव", "किंमत", "rate", "price", "mandi", "बाजार", "market", "दर", "sell", "विकणे"],
    "crop": ["पीक", "crop", "लागवड", "sow", "plant", "कोणते पीक", "which crop", "काय करू"],
    "weather": ["पाऊस", "rain", "weather", "हवामान", "temperature", "तापमान", "forecast"],
    "soil": ["माती", "soil", "जमीन", "भूमी", "land"],
    "scheme": ["योजना", "scheme", "subsidy", "अनुदान", "सरकार", "government", "सबसिडी"],
    "ndvi": ["ndvi", "satellite", "उपग्रह", "vegetation", "पिकांसाठी"],
    "pest": ["कीड", "pest", "disease", "रोग", "spray", "फवारणी"],
    "fertilizer": ["खत", "fertilizer", "urea", "DAP", "खते"],
    "water": ["पाणी", "irrigation", "सिंचन", "water"],
}
