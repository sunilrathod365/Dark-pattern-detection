"""
API routes for Dark Pattern Detection.

Every request gets a unique request_id so you can trace each upload in logs.
No result caching — every upload triggers a fresh analysis pipeline run.
"""

import uuid
import time as _time
import tempfile
import os
import logging
from pathlib import Path
from typing import Optional, List

from fastapi import APIRouter, UploadFile, File, HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from ..schemas.responses import (
    MultiAnalysisResponse,
    ImageResult,
    HealthResponse,
)
from ..services.analyzer import AnalysisOrchestrator
from ..config import settings
from ..utils.image_utils import validate_image

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["analysis"])

# ── Global analyzer (models stay loaded; state is per-request, not global) ────
analyzer: Optional[AnalysisOrchestrator] = None


# ── Request body schemas ───────────────────────────────────────────────────────

class URLRequest(BaseModel):
    url: str


# ── Helpers ───────────────────────────────────────────────────────────────────

def _no_cache_headers() -> dict:
    """Response headers that prevent any HTTP-level caching."""
    return {
        "Cache-Control": "no-store, no-cache, must-revalidate, max-age=0",
        "Pragma": "no-cache",
        "Expires": "0",
    }


def _resolve_yolo_path() -> str:
    candidates = [
        settings.YOLO_MODEL_PATH,
        Path(__file__).parent.parent.parent / settings.YOLO_MODEL_PATH,
        Path(__file__).parent.parent.parent / "yolov8n.pt",
        Path.cwd() / settings.YOLO_MODEL_PATH,
        Path.cwd() / "yolov8n.pt",
    ]
    for p in candidates:
        resolved = Path(p).resolve()
        if resolved.exists():
            logger.info(f"✅ YOLO model found: {resolved}")
            return str(resolved)
    logger.warning("⚠️  No local YOLO model — defaulting to yolov8n.pt (auto-download)")
    return "yolov8n.pt"


def get_analyzer() -> AnalysisOrchestrator:
    """
    Return the global AnalysisOrchestrator.

    Models are loaded ONCE at startup and reused across requests.
    The analysis pipeline itself is stateless — no result caching.
    """
    global analyzer
    if analyzer is None:
        logger.info("=" * 50)
        logger.info("Initialising AnalysisOrchestrator…")
        yolo_path  = _resolve_yolo_path()
        analyzer = AnalysisOrchestrator(
            yolo_model_path      = yolo_path,
            nlp_model_name       = settings.NLP_MODEL_NAME,
            confidence_threshold = settings.CONFIDENCE_THRESHOLD,
            ocr_languages        = settings.ocr_languages_list,
            ocr_gpu              = settings.OCR_GPU,
            google_api_key       = settings.GOOGLE_API_KEY if settings.gemini_enabled else "",
        )
        analyzer.load_models()
        logger.info("✅ AnalysisOrchestrator ready")
    return analyzer


# ── Health ─────────────────────────────────────────────────────────────────────

@router.get("/health", response_model=HealthResponse)
async def health_check():
    global analyzer
    loaded = analyzer is not None and analyzer.models_loaded
    return HealthResponse(
        status="healthy" if loaded else "loading",
        version="2.0.0",
        models_loaded=loaded,
    )


# ── Upload endpoint (multi-file, no caching) ───────────────────────────────────

@router.post("/analyze/upload")
async def analyze_upload(
    files: List[UploadFile] = File(..., description="One or more UI screenshot images"),
):
    """
    Analyse one or more uploaded images for dark patterns.

    • Every call gets a unique request_id — shown in logs for tracing.
    • File bytes are read fresh every time — no stream reuse.
    • Temporary files are always unique (tempfile.NamedTemporaryFile).
    • Response headers disable HTTP caching.
    • No in-memory result cache.
    """
    request_id = str(uuid.uuid4())[:8]   # Short ID for log readability
    start      = _time.perf_counter()

    logger.info("=" * 60)
    logger.info(f"📸 [req:{request_id}] NEW UPLOAD — {len(files)} file(s)")
    logger.info("=" * 60)

    if not files:
        raise HTTPException(status_code=400, detail="No files provided")

    service = get_analyzer()
    results: List[ImageResult] = []

    for idx, upload_file in enumerate(files, start=1):
        temp_path: Optional[str] = None
        fname = upload_file.filename or f"image_{idx}"

        try:
            logger.info(f"  [{request_id}] Processing file {idx}/{len(files)}: {fname}")

            # ── Validate extension ─────────────────────────────────────────
            ext = Path(fname).suffix.lower().lstrip(".")
            if not ext:
                ext = "png"   # fallback for files without extension

            if ext not in settings.allowed_extensions_list:
                raise HTTPException(
                    status_code=400,
                    detail=f"Unsupported format '.{ext}'. Allowed: {', '.join(settings.allowed_extensions_list)}",
                )

            # ── Read raw bytes (always fresh — no stream caching) ──────────
            await upload_file.seek(0)          # Critical: reset stream position
            content = await upload_file.read()

            logger.info(f"  [{request_id}] {fname}: {len(content):,} bytes read")

            if len(content) == 0:
                raise HTTPException(status_code=400, detail=f"Empty file: {fname}")

            if not validate_image(content, settings.MAX_IMAGE_SIZE):
                raise HTTPException(
                    status_code=400,
                    detail=f"Invalid or oversized image: {fname} (max {settings.MAX_IMAGE_SIZE // 1_048_576} MB)",
                )

            # ── Write to a uniquely-named temp file ────────────────────────
            with tempfile.NamedTemporaryFile(
                delete=False,
                suffix=f"_{request_id}_{idx}.{ext}",
                prefix="dpd_",
            ) as tmp:
                tmp.write(content)
                temp_path = tmp.name

            logger.info(f"  [{request_id}] Saved to temp: {temp_path}")

            output_dir = tempfile.mkdtemp(prefix=f"dpd_out_{request_id}_{idx}_")

            # ── Run analysis pipeline (always fresh per request) ───────────
            logger.info(f"  [{request_id}] 🤖 Starting analysis pipeline for {fname}…")
            result: ImageResult = await service.analyze_image_to_result(
                image_path   = temp_path,
                image_name   = fname,
                output_dir   = output_dir,
                request_id   = request_id,
            )

            elapsed = round(_time.perf_counter() - start, 2)
            logger.info(
                f"  [{request_id}] ✅ {fname} → {result.total_patterns} pattern(s) "
                f"found in {elapsed}s"
            )
            results.append(result)

        except HTTPException:
            raise
        except Exception as exc:
            logger.error(
                f"  [{request_id}] ❌ Error on {fname}: {exc}", exc_info=True
            )
            # Don't abort the whole batch — return an empty result for this file
            results.append(
                ImageResult(image_name=fname, total_patterns=0, patterns=[])
            )
        finally:
            if temp_path and os.path.exists(temp_path):
                try:
                    os.unlink(temp_path)
                    logger.debug(f"  [{request_id}] Cleaned up {temp_path}")
                except Exception:
                    pass

    total_time = round(_time.perf_counter() - start, 2)
    logger.info(f"[req:{request_id}] 🏁 Upload complete in {total_time}s")

    response_data = MultiAnalysisResponse(
        success         = True,
        source          = "upload",
        total_images    = len(results),
        results         = results,
        processing_time = total_time,
    )

    return JSONResponse(
        content    = response_data.model_dump(),
        headers    = _no_cache_headers(),
    )


# ── URL analysis endpoint ──────────────────────────────────────────────────────

@router.post("/analyze/url")
async def analyze_url(body: URLRequest):
    """
    Analyse a website URL for dark patterns.
    Frontend sends JSON body: { "url": "https://..." }
    """
    request_id = str(uuid.uuid4())[:8]
    url        = body.url.strip()
    start      = _time.perf_counter()

    logger.info("=" * 60)
    logger.info(f"🌐 [req:{request_id}] URL ANALYSIS: {url}")
    logger.info("=" * 60)

    if not url.startswith(("http://", "https://")):
        raise HTTPException(status_code=400, detail="URL must start with http:// or https://")

    try:
        service    = get_analyzer()
        output_dir = tempfile.mkdtemp(prefix=f"dpd_url_{request_id}_")

        response: MultiAnalysisResponse = await service.analyze_url_to_response(
            url        = url,
            output_dir = output_dir,
            request_id = request_id,
        )

        total_time = round(_time.perf_counter() - start, 2)
        logger.info(
            f"[req:{request_id}] ✅ URL done in {total_time}s — "
            f"{sum(r.total_patterns for r in response.results)} pattern(s)"
        )

        return JSONResponse(
            content = response.model_dump(),
            headers = _no_cache_headers(),
        )

    except HTTPException:
        raise
    except Exception as exc:
        logger.error(f"[req:{request_id}] ❌ URL analysis error: {exc}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(exc))


# ── Pattern catalogue ──────────────────────────────────────────────────────────

@router.get("/patterns")
async def get_pattern_types():
    return {
        "patterns": {
            "confirmshaming": {
                "name": "Confirmshaming", "severity": "high",
                "description": "Guilt-inducing language to manipulate user choice",
                "examples": ["No, I don't like saving money", "I prefer paying full price"],
            },
            "forced_action": {
                "name": "Forced Action", "severity": "high",
                "description": "Mandatory actions the user may not want",
                "examples": ["Must sign in with Facebook", "Required to subscribe"],
            },
            "misdirection": {
                "name": "Misdirection", "severity": "medium",
                "description": "Misleading visual hierarchy or confusing language",
                "examples": ["Hidden decline buttons", "Confusing double negatives"],
            },
            "scarcity": {
                "name": "Scarcity", "severity": "medium",
                "description": "Artificial scarcity to create purchase pressure",
                "examples": ["Only 2 left in stock!", "Limited quantity"],
            },
            "urgency": {
                "name": "Urgency", "severity": "medium",
                "description": "False urgency to rush decision-making",
                "examples": ["Offer expires in 5 minutes!", "Last chance!"],
            },
            "hidden_costs": {
                "name": "Hidden Costs", "severity": "high",
                "description": "Undisclosed fees shown late in checkout",
                "examples": ["Plus shipping fees", "Taxes not included"],
            },
            "preselection": {
                "name": "Preselection", "severity": "low",
                "description": "Pre-selected options that benefit the company",
                "examples": ["Pre-checked newsletter", "Opt-in by default"],
            },
            "roach_motel": {
                "name": "Roach Motel", "severity": "high",
                "description": "Easy to get in, hard to cancel or leave",
                "examples": ["Buried unsubscribe link", "Confusing cancellation flow"],
            },
        }
    }
