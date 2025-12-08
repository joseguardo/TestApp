from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import templates, presentations, files, generation
import os
import logging
from dotenv import load_dotenv
from pathlib import Path

# Load environment variables
env_path = Path(__file__).parent.parent / ".env"
load_dotenv(env_path)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Validate environment variables
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
if not OPENAI_API_KEY or OPENAI_API_KEY == "your_openai_api_key_here":
    logger.warning("⚠️  OPENAI_API_KEY not configured. AI-assisted features will not work.")
    logger.warning("   Please set OPENAI_API_KEY in backend/.env file")
else:
    logger.info("✓ OPENAI_API_KEY configured")

app = FastAPI(
    title="PowerPoint Generation API",
    description="API for analyzing PowerPoint templates and generating filled presentations",
    version="1.0.0"
)

# CORS middleware for frontend communication
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(templates.router)
app.include_router(presentations.router)
app.include_router(files.router)
app.include_router(generation.router)


@app.get("/")
async def root():
    return {
        "message": "PowerPoint Generation API",
        "docs": "/docs",
        "version": "1.0.0"
    }


@app.get("/health")
async def health():
    return {"status": "healthy"}
