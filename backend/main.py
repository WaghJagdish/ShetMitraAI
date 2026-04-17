"""
main.py — FastAPI Application Entry Point
=========================================
ShetMitra AI Backend Server

Run with:
    cd ui-design
    uvicorn backend.main:app --reload --port 8000
"""

import os
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

# Load .env file if present
try:
    from dotenv import load_dotenv
    load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))
    load_dotenv(os.path.join(os.path.dirname(__file__), "..", ".env"))
except ImportError:
    pass  # python-dotenv not installed — use system env vars

from backend.routes.voice import router as voice_router
from backend.routes.chat import router as chat_router

# ---------------------------------------------------------------------------
# LOGGING
# ---------------------------------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("shetmitra")


# ---------------------------------------------------------------------------
# LIFESPAN (startup / shutdown)
# ---------------------------------------------------------------------------

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup checks and warm-up."""
    logger.info("=" * 60)
    logger.info("🌾 ShetMitra AI Backend Starting...")
    logger.info("=" * 60)

    # Check Gemini key
    gemini_key = os.getenv("GEMINI_API_KEY", "")
    if gemini_key:
        logger.info(f"✅ Gemini API key configured (***{gemini_key[-4:]})")
    else:
        logger.warning("⚠️  GEMINI_API_KEY not set — will use rich template fallbacks")

    # Service status checks
    try:
        from backend.services.tts_service import get_tts_status
        from backend.services.stt_service import get_stt_status
        from backend.services.llm_service import get_llm_status

        tts_status = get_tts_status()
        stt_status = get_stt_status()
        llm_status = get_llm_status()

        logger.info(f"TTS: {tts_status['status']}")
        logger.info(f"STT: {stt_status['status']} (Whisper loads on first use)")
        logger.info(f"LLM: {llm_status['status']}")
        logger.info("=" * 60)
        logger.info("🚀 Backend ready at http://localhost:8000")
        logger.info("📖 Docs at http://localhost:8000/docs")
        logger.info("=" * 60)
    except Exception as e:
        logger.error(f"Startup check failed: {e}")

    yield  # Server runs here

    logger.info("🌾 ShetMitra AI Backend shutting down...")


# ---------------------------------------------------------------------------
# APP CREATION
# ---------------------------------------------------------------------------

app = FastAPI(
    title="ShetMitra AI API",
    description="🌾 AI-powered agricultural assistant for Indian farmers. "
                "Provides voice interaction, market intelligence, and GIS-powered advice.",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)


# ---------------------------------------------------------------------------
# CORS — allow Vite dev server (port 5173) and any other frontend
# ---------------------------------------------------------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",   # Vite dev server
        "http://localhost:3000",   # Create React App
        "http://127.0.0.1:5173",
        "http://127.0.0.1:3000",
        "*",                       # Remove this in production!
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------------------------------------------------------------------------
# ROUTES
# ---------------------------------------------------------------------------
app.include_router(voice_router, tags=["Voice"])
app.include_router(chat_router, tags=["Chat & Market"])


# ---------------------------------------------------------------------------
# HEALTH & INFO ENDPOINTS
# ---------------------------------------------------------------------------

@app.get("/", tags=["Health"])
async def root():
    return JSONResponse(content={
        "name": "ShetMitra AI Backend",
        "version": "1.0.0",
        "status": "running",
        "tagline": "Built by Farmers. Powered by AI.",
        "endpoints": {
            "voice": "POST /voice",
            "chat": "POST /chat",
            "market": "GET /market?location=Nagpur",
            "weather": "GET /weather?location=Nagpur",
            "schemes": "GET /schemes",
            "health": "GET /health",
            "docs": "GET /docs",
        },
    })


@app.get("/health", tags=["Health"])
async def health_check():
    """Detailed health check for all services."""
    from backend.services.tts_service import get_tts_status
    from backend.services.stt_service import get_stt_status
    from backend.services.llm_service import get_llm_status

    try:
        return JSONResponse(content={
            "status": "healthy",
            "services": {
                "stt": get_stt_status(),
                "tts": get_tts_status(),
                "llm": get_llm_status(),
                "gis": {"status": "ready", "mode": "simulation"},
            },
        })
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"status": "degraded", "error": str(e)},
        )
