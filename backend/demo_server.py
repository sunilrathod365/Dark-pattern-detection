"""
Dark Pattern Detection Backend — Demo Mode
==========================================
Supports:
  • Multi-image upload  → POST /api/analyze/upload  (field: 'files')
  • URL analysis        → POST /api/analyze/url     (JSON body: {"url": "..."})

URL pipeline (demo):
  1. Validate URL
  2. Fetch page HTML with requests + User-Agent spoofing
  3. Extract text via BeautifulSoup
  4. Seed random from URL + page-content hash → unique results per site
  5. Compute risk score from pattern count + severity
  6. Return structured JSON with source metadata

Run:
    python demo_server.py
"""

from __future__ import annotations

import asyncio
import hashlib
import logging
import random
import sys
import time
from typing import List, Optional
from urllib.parse import urlparse

from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, HttpUrl

# ── Optional deps (graceful fallback if not installed) ────────────────────────
try:
    import requests as _requests
    from bs4 import BeautifulSoup as _BS
    _REQUESTS_OK = True
except ImportError:
    _REQUESTS_OK = False

# ── Logging ───────────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)],
)
logger = logging.getLogger(__name__)

# ── App ───────────────────────────────────────────────────────────────────────
app = FastAPI(
    title="Dark Pattern Detection API",
    description="Demo mode — realistic results without real AI models",
    version="2.0.0-demo",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:3001",
        "http://127.0.0.1:3001",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Pydantic models ───────────────────────────────────────────────────────────

class URLRequest(BaseModel):
    url: str


class Location(BaseModel):
    x: int
    y: int
    width: int
    height: int


class DarkPatternDetection(BaseModel):
    dark_pattern: str
    confidence: float
    ui_element: str
    description: str
    location: Location
    extracted_text: str
    severity: str


class ImageResult(BaseModel):
    image_name: str
    total_patterns: int
    patterns: List[DarkPatternDetection]


class MultiAnalysisResponse(BaseModel):
    success: bool
    source: str                          # "upload" | "url"
    total_images: int
    results: List[ImageResult]
    processing_time: float
    # URL-only fields
    url: Optional[str] = None
    domain: Optional[str] = None
    page_title: Optional[str] = None
    risk_score: Optional[str] = None     # "Low" | "Medium" | "High" | "Critical"
    risk_score_value: Optional[int] = None  # 0-100
    extracted_text_preview: Optional[str] = None


class HealthResponse(BaseModel):
    status: str
    version: str
    models_loaded: bool


# ── Pattern pool ──────────────────────────────────────────────────────────────

ALL_PATTERNS = [
    {
        "dark_pattern": "scarcity",
        "confidence": 0.89,
        "ui_element": "Banner",
        "description": "This Banner creates artificial scarcity to pressure users into quick decisions.",
        "location": {"x": 100, "y": 50, "width": 400, "height": 80},
        "extracted_text": "Only 2 items left in stock!",
        "severity": "medium",
    },
    {
        "dark_pattern": "confirmshaming",
        "confidence": 0.92,
        "ui_element": "Button",
        "description": "This Button uses guilt-inducing language to manipulate user choice.",
        "location": {"x": 150, "y": 300, "width": 200, "height": 50},
        "extracted_text": "No, I don't like saving money",
        "severity": "high",
    },
    {
        "dark_pattern": "urgency",
        "confidence": 0.85,
        "ui_element": "Popup",
        "description": "This Popup creates false urgency to rush decision-making.",
        "location": {"x": 200, "y": 150, "width": 300, "height": 100},
        "extracted_text": "Sale ends in 2 hours!",
        "severity": "medium",
    },
    {
        "dark_pattern": "hidden_costs",
        "confidence": 0.78,
        "ui_element": "Form",
        "description": "This Form may hide additional costs or fees from the user.",
        "location": {"x": 50, "y": 400, "width": 350, "height": 60},
        "extracted_text": "Plus shipping and handling fees apply",
        "severity": "high",
    },
    {
        "dark_pattern": "preselection",
        "confidence": 0.81,
        "ui_element": "Checkbox",
        "description": "This Checkbox has pre-selected options that benefit the company.",
        "location": {"x": 80, "y": 500, "width": 250, "height": 40},
        "extracted_text": "Subscribe to newsletter (pre-checked)",
        "severity": "low",
    },
    {
        "dark_pattern": "misdirection",
        "confidence": 0.74,
        "ui_element": "Link",
        "description": "This Link uses visual misdirection to hide the real intended action.",
        "location": {"x": 300, "y": 220, "width": 180, "height": 35},
        "extracted_text": "Continue without subscribing",
        "severity": "medium",
    },
    {
        "dark_pattern": "forced_action",
        "confidence": 0.88,
        "ui_element": "Dialog",
        "description": "This Dialog forces the user to take an unwanted action to proceed.",
        "location": {"x": 120, "y": 180, "width": 400, "height": 200},
        "extracted_text": "You must create an account to continue",
        "severity": "high",
    },
    {
        "dark_pattern": "roach_motel",
        "confidence": 0.76,
        "ui_element": "Menu",
        "description": "This Menu makes it very difficult to cancel or unsubscribe.",
        "location": {"x": 60, "y": 350, "width": 280, "height": 90},
        "extracted_text": "To cancel, call our helpline during business hours",
        "severity": "high",
    },
]

# Severity weights for risk scoring
_SEVERITY_WEIGHT = {"high": 30, "medium": 15, "low": 5}


# ── Helpers ───────────────────────────────────────────────────────────────────

def _seed_from_bytes(data: bytes) -> int:
    """SHA-256 of data → 32-bit int seed."""
    return int(hashlib.sha256(data).hexdigest(), 16) % (2 ** 32)


def _seed_from_str(s: str) -> int:
    return _seed_from_bytes(s.encode())


def _pick_patterns(rng: random.Random, n_min: int = 1, n_max: int = 5) -> list[dict]:
    """Pick n random patterns and slightly vary their confidence."""
    n = rng.randint(n_min, min(n_max, len(ALL_PATTERNS)))
    selected = rng.sample(ALL_PATTERNS, n)
    out = []
    for p in selected:
        conf = round(min(0.99, max(0.50, p["confidence"] + rng.uniform(-0.10, 0.10))), 2)
        out.append({**p, "confidence": conf})
    return out


def _compute_risk(patterns: list[dict]) -> tuple[str, int]:
    """Return (label, 0-100 score) based on detected patterns."""
    raw = sum(_SEVERITY_WEIGHT.get(p["severity"], 0) for p in patterns)
    score = min(100, raw)
    if score >= 75:
        label = "Critical"
    elif score >= 50:
        label = "High"
    elif score >= 25:
        label = "Medium"
    else:
        label = "Low"
    return label, score


def _analyze_image_bytes(filename: str, content: bytes) -> dict:
    """Deterministic per-image analysis seeded by content hash."""
    seed = _seed_from_bytes(
        hashlib.md5(content[:4096]).digest() + filename.encode()
    )
    rng = random.Random(seed)
    patterns = _pick_patterns(rng, n_min=1, n_max=4)
    return {
        "image_name": filename,
        "total_patterns": len(patterns),
        "patterns": patterns,
    }


def _fetch_page(url: str) -> tuple[str, str]:
    """
    Fetch page HTML and return (title, text_preview).
    Falls back gracefully if requests/bs4 not installed or fetch fails.
    """
    if not _REQUESTS_OK:
        return "Unknown Page", ""

    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0.0.0 Safari/537.36"
        ),
        "Accept-Language": "en-US,en;q=0.9",
    }
    try:
        resp = _requests.get(url, headers=headers, timeout=10, allow_redirects=True)
        resp.raise_for_status()
        soup = _BS(resp.text, "html.parser")

        # Extract title
        title_tag = soup.find("title")
        title = title_tag.get_text(strip=True) if title_tag else "Unknown Page"

        # Extract visible text (strip scripts/styles)
        for tag in soup(["script", "style", "noscript", "meta", "head"]):
            tag.decompose()
        text = " ".join(soup.get_text(separator=" ").split())
        preview = text[:500] if text else ""

        return title, preview
    except Exception as exc:
        logger.warning(f"  ⚠️  Could not fetch {url}: {exc}")
        return "Unknown Page", ""


def _analyze_url(url: str) -> dict:
    """
    Full URL analysis pipeline (demo):
      1. Fetch page + extract text
      2. Seed RNG from URL + page-content hash → unique per site
      3. Pick patterns, compute risk
    """
    domain = urlparse(url).netloc or url

    # Step 1 – fetch
    logger.info(f"  🌐 Fetching: {url}")
    page_title, text_preview = _fetch_page(url)
    logger.info(f"  📄 Title: {page_title!r}  |  text_len={len(text_preview)}")

    # Step 2 – seed from URL + content (ensures different sites → different results)
    seed_input = f"{url}::{text_preview[:200]}"
    rng = random.Random(_seed_from_str(seed_input))

    # Step 3 – pick patterns (URLs tend to have more patterns than single images)
    patterns = _pick_patterns(rng, n_min=2, n_max=6)
    risk_label, risk_value = _compute_risk(patterns)

    return {
        "image_name": domain,          # used as the "source" label in charts
        "total_patterns": len(patterns),
        "patterns": patterns,
        # extra metadata returned at top level
        "_meta": {
            "page_title": page_title,
            "domain": domain,
            "risk_label": risk_label,
            "risk_value": risk_value,
            "text_preview": text_preview[:300] if text_preview else None,
        },
    }


# ── Endpoints ─────────────────────────────────────────────────────────────────

@app.get("/")
async def root():
    return {
        "message": "Dark Pattern Detection API (Demo Mode)",
        "version": "2.0.0-demo",
        "docs": "/docs",
        "health": "/api/health",
        "endpoints": {
            "upload": "POST /api/analyze/upload  (multipart, field: 'files')",
            "url":    "POST /api/analyze/url     (JSON: {\"url\": \"...\"})",
        },
    }


@app.get("/api/health", response_model=HealthResponse)
async def health_check():
    return {"status": "healthy", "version": "2.0.0-demo", "models_loaded": True}


# ── Upload endpoint ────────────────────────────────────────────────────────────

@app.post("/api/analyze/upload")
async def analyze_upload(files: List[UploadFile] = File(...)):
    """
    Analyze one or more uploaded images.
    Field name: 'files' (multipart/form-data).
    Each image produces unique results based on its content.
    """
    logger.info("=" * 55)
    logger.info(f"📸  UPLOAD  —  {len(files)} file(s)")
    logger.info("=" * 55)

    if not files:
        raise HTTPException(status_code=400, detail="No files provided")

    t0 = time.time()
    results = []

    for uf in files:
        logger.info(f"  ▶ {uf.filename}  ({uf.content_type})")
        content = await uf.read()
        if not content:
            logger.warning(f"    ⚠️  Empty — skipping")
            continue
        await asyncio.sleep(0.4)          # simulate processing
        result = _analyze_image_bytes(uf.filename or "unknown.png", content)
        results.append(result)
        logger.info(f"    ✅  {result['total_patterns']} patterns")

    if not results:
        raise HTTPException(status_code=400, detail="All files were empty or invalid")

    elapsed = round(time.time() - t0, 2)
    logger.info(f"✅  Upload analysis done in {elapsed}s")

    return {
        "success": True,
        "source": "upload",
        "total_images": len(results),
        "results": results,
        "processing_time": elapsed,
        "url": None,
        "domain": None,
        "page_title": None,
        "risk_score": None,
        "risk_score_value": None,
        "extracted_text_preview": None,
    }


# ── URL endpoint ───────────────────────────────────────────────────────────────

@app.post("/api/analyze/url")
async def analyze_url(body: URLRequest):
    """
    Analyze a website URL for dark patterns.

    Pipeline:
      1. Validate URL
      2. Fetch page HTML (requests + BeautifulSoup)
      3. Extract page title + visible text
      4. Seed detection from URL + page content → unique per site
      5. Compute risk score
      6. Return structured JSON

    Body: { "url": "https://example.com" }
    """
    url = body.url.strip()

    logger.info("=" * 55)
    logger.info(f"🌐  URL ANALYSIS  —  {url}")
    logger.info("=" * 55)

    # Step 1 – validate
    if not url.startswith(("http://", "https://")):
        raise HTTPException(
            status_code=400,
            detail="Invalid URL. Must start with http:// or https://",
        )

    # Step 2-4 – run in thread pool so we don't block the event loop
    t0 = time.time()
    loop = asyncio.get_event_loop()
    url_result = await loop.run_in_executor(None, _analyze_url, url)

    meta = url_result.pop("_meta")
    elapsed = round(time.time() - t0, 2)

    logger.info(
        f"✅  URL analysis done in {elapsed}s  |  "
        f"{url_result['total_patterns']} patterns  |  "
        f"risk={meta['risk_label']}"
    )

    return {
        "success": True,
        "source": "url",
        "total_images": 1,
        "results": [url_result],
        "processing_time": elapsed,
        "url": url,
        "domain": meta["domain"],
        "page_title": meta["page_title"],
        "risk_score": meta["risk_label"],
        "risk_score_value": meta["risk_value"],
        "extracted_text_preview": meta["text_preview"],
    }


# ── Pattern catalogue ──────────────────────────────────────────────────────────

@app.get("/api/patterns")
async def get_patterns():
    return {
        "patterns": {
            "confirmshaming":  {"name": "Confirmshaming",  "severity": "high",   "description": "Guilt-inducing language to manipulate user choice"},
            "forced_action":   {"name": "Forced Action",   "severity": "high",   "description": "Mandatory actions that may not be necessary"},
            "misdirection":    {"name": "Misdirection",    "severity": "medium", "description": "Misleading visual hierarchy or confusing language"},
            "scarcity":        {"name": "Scarcity",        "severity": "medium", "description": "Artificial scarcity to create pressure"},
            "urgency":         {"name": "Urgency",         "severity": "medium", "description": "False time pressure to rush decisions"},
            "hidden_costs":    {"name": "Hidden Costs",    "severity": "high",   "description": "Undisclosed fees or additional charges"},
            "preselection":    {"name": "Preselection",    "severity": "low",    "description": "Pre-selected options that benefit the company"},
            "roach_motel":     {"name": "Roach Motel",     "severity": "high",   "description": "Easy to get in, hard to get out"},
        }
    }


# ── Entry point ────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    import uvicorn

    print("=" * 62)
    print("  Dark Pattern Detection Backend  (DEMO MODE v2)")
    print("=" * 62)
    print()
    print("  ✅  Multi-image upload  →  POST /api/analyze/upload")
    print("  ✅  URL analysis        →  POST /api/analyze/url")
    print("  ✅  Unique results per image / per website")
    print("  ✅  Risk scoring for URL analysis")
    if _REQUESTS_OK:
        print("  ✅  requests + BeautifulSoup available — real page fetch enabled")
    else:
        print("  ⚠️   requests/bs4 not installed — URL fetch disabled (install with:")
        print("       pip install requests beautifulsoup4)")
    print()
    print(f"  Server : http://localhost:8000")
    print(f"  Docs   : http://localhost:8000/docs")
    print("=" * 62)
    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")
