"""
Analysis Orchestrator — coordinates the full dark-pattern detection pipeline.

Design principles (no caching between requests):
  - All per-request state lives in local variables inside async methods.
  - The orchestrator itself stores ONLY loaded model objects (stateless wrt data).
  - Every call to analyze_image_to_result() / analyze_url_to_response() is
    completely independent: different temp files, different OCR runs, different
    NLP inference, different result objects.
  - Google Gemini Vision API is called when GOOGLE_API_KEY is configured.
"""

import cv2
import numpy as np
import logging
import asyncio
import re
import time as _time
from pathlib import Path
from typing import Dict, Any, List, Optional
from concurrent.futures import ThreadPoolExecutor

from ..models import VisionModel, NLPModel, MultiModalFusion
from .ocr import OCRService
from .detector import DarkPatternDetector
from ..schemas.responses import (
    DarkPatternDetection,
    BoundingBox,
    ImageResult,
    MultiAnalysisResponse,
    AnalysisResponse,
)
from ..utils.image_utils import draw_bounding_boxes, save_image

logger = logging.getLogger(__name__)

# Thread pool for CPU-bound model inference (models are thread-safe after load)
_executor = ThreadPoolExecutor(max_workers=4)


# ── Extended dark pattern keyword rules ───────────────────────────────────────

DARK_PATTERN_RULES: Dict[str, List[str]] = {
    "urgency": [
        r"limited\s*time\s*(?:offer|deal|only)?",
        r"offer\s*ends?\s*(?:soon|today|tonight|midnight|in\s*\d+)",
        r"(?:hurry|act\s*now|don[''']?t\s*miss\s*out|don[''']?t\s*wait)",
        r"last\s*chance",
        r"now\s*or\s*never",
        r"expires?\s*(?:soon|in\s*\d+|today|tonight)",
        r"deal\s*expires?",
        r"sale\s*ends?",
        r"\d+\s*(?:hours?|minutes?|seconds?|days?)\s*(?:only|left|remaining|to\s*go)",
        r"(?:flash|lightning)\s*(?:sale|deal)",
        r"today\s*only",
        r"time\s*is\s*running\s*out",
        r"countdown",
        r"exclusive\s*(?:limited|time)",
        r"ending\s*(?:soon|today)",
        r"order\s*(?:now|today)\s*(?:and|to)",
        r"midnight\s*special",
    ],
    "scarcity": [
        r"only\s*\d+\s*(?:left|remaining|in\s*stock|available)",
        r"limited\s*(?:stock|quantity|supply|availability|edition|seats|spots)",
        r"almost\s*(?:gone|sold\s*out)",
        r"(?:selling|going)\s*(?:fast|quickly|like\s*hot\s*cakes)",
        r"low\s*stock",
        r"few\s*(?:left|remaining|available)",
        r"(?:out|running)\s*of\s*stock",
        r"(?:high\s*demand|popular|trending)",
        r"\d+\s*(?:people|others?|shoppers?)\s*(?:viewing|looking|bought|purchased)",
        r"in\s*high\s*demand",
        r"sold\s*out",
        r"reserve\s*your\s*(?:spot|seat|place)",
        r"(?:grab|get)\s*yours?\s*(?:before|while)",
        r"exclusive\s*(?:access|offer|membership)",
        r"spots?\s*(?:left|remaining|available)",
    ],
    "confirmshaming": [
        r"no[,\s]*(?:thanks?|thank\s*you)[^a-z]",
        r"i\s*(?:don[''']?t|do\s*not)\s*want\s*(?:to\s*save|to\s*get|this|the\s*deal|discounts?)",
        r"i\s*prefer\s*(?:paying|to\s*pay)\s*(?:more|full\s*price|extra)",
        r"i[''']?m\s*(?:not\s*interested|ok\s*with\s*paying|fine\s*without)",
        r"no[,\s]*i\s*(?:hate|don[''']?t\s*like|prefer\s*not)",
        r"decline\s*(?:the\s*)?(?:offer|discount|savings?)",
        r"i[''']?ll\s*pass",
        r"(?:skip|ignore)\s*(?:this|the)\s*(?:offer|discount|savings?|deal)",
        r"continue\s*without\s*(?:saving|discount|premium|offer)",
        r"no\s*(?:thank[s]?|thanks)[.,!]?\s*i",
        r"i\s*don[''']?t\s*(?:like|want|need)\s*(?:saving|savings|deals|offers)",
    ],
    "hidden_costs": [
        r"(?:plus|additional|extra)\s*(?:fees?|charges?|costs?|taxes?|surcharges?)",
        r"(?:shipping|handling|processing|service|booking|convenience)\s*(?:fees?|costs?|charges?)",
        r"taxes?\s*(?:not\s*included|extra|additional|apply|and\s*fees?)",
        r"see\s*(?:terms|t&c|conditions|details|full\s*price)",
        r"subject\s*to\s*(?:fees?|charges?|availability|terms)",
        r"(?:billed|charged)\s*(?:annually|monthly|separately)",
        r"auto(?:matically)?\s*(?:renews?|charged|billed)",
        r"after\s*(?:trial|free\s*period)\s*(?:you['ll]?\s*be\s*charged|billed)",
        r"(?:final|total)\s*price\s*(?:may\s*differ|calculated\s*at)",
        r"(?:resort|hotel|service)\s*fees?",
        r"mandatory\s*(?:gratuity|service\s*charge)",
        r"excludes?\s*(?:taxes?|fees?|shipping)",
        r"starting\s*(?:at|from)\s*\$?\d",
        r"as\s*low\s*as\s*\$?\d",
    ],
    "forced_action": [
        r"(?:must|required\s*to|need\s*to|have\s*to)\s*(?:sign\s*(?:up|in)|register|subscribe|create\s*account)",
        r"(?:continue|proceed)\s*with\s*(?:facebook|google|apple|social\s*login)",
        r"mandatory\s*(?:sign[- ]?up|registration|subscription)",
        r"(?:to\s*(?:access|view|continue|proceed|download))[^.]*(?:must|required|need\s*to|sign\s*up)",
        r"create\s*(?:an?\s*)?account\s*to\s*(?:continue|proceed|access)",
        r"login\s*(?:required|to\s*continue)",
        r"(?:you\s*must|you\s*need\s*to|you\s*have\s*to)\s*(?:agree|accept|confirm)",
        r"by\s*(?:clicking|continuing|using)\s*you\s*agree",
        r"mandatory\s*(?:field|selection|choice)",
        r"(?:agree\s*to\s*receive|consent\s*to\s*marketing)\s*(?:emails|offers)",
    ],
    "preselection": [
        r"(?:pre[- ]?selected|already\s*(?:checked|selected|opted\s*in))",
        r"(?:subscribe|sign\s*up)?\s*(?:for|to)\s*(?:newsletter|emails?|updates?|marketing|promotional)\s*(?:by\s*default)?",
        r"(?:yes[,!]?\s*i\s*want|i[''']?d\s*like)\s*to\s*receive",
        r"opt[- ]?(?:in|out)\s*(?:by\s*default|automatically)",
        r"default(?:ly)?\s*(?:selected|checked|enrolled|opted)",
        r"(?:automatically\s*enrolled|automatically\s*subscribed)",
        r"uncheck\s*(?:to\s*)?(?:opt\s*out|decline|remove)",
        r"remove\s*the\s*tick\s*to",
        r"(?:unless|except)\s*you\s*(?:opt\s*out|unsubscribe|deselect)",
        r"by\s*default,?\s*(?:you[''']?re|you\s*are|we[''']?ll)",
    ],
    "misdirection": [
        r"(?:recommended|suggested|best\s*value|most\s*popular)\s*(?:plan|option|choice)",
        r"(?:free|complimentary)\s*(?:trial|period)\s*then\s*\$?\d",
        r"(?:cancel|unsubscribe)\s*(?:anytime|at\s*any\s*time)\b",
        r"(?:easy|hassle[- ]?free)\s*cancell?ation\b",  # often ironic
        r"(?:\[|\()\s*(?:x|close|✕)\s*(?:\]|\))",  # tiny close buttons mentioned in text
        r"(?:see\s*what[''']s|find\s*out\s*what)\s*(?:you[''']?ve|you\s*have)\s*won",
        r"(?:you[''']?(?:ve|'ve)\s*been\s*selected|you\s*are\s*(?:a\s*)?winner)",
        r"(?:claim|collect)\s*your\s*(?:prize|reward|gift)",
        r"sponsored\s*content",
        r"(?:partner|affiliate)\s*(?:content|offer|link)",
    ],
    "roach_motel": [
        r"(?:cancel|unsubscribe)\s*(?:anytime|any\s*time)[^\w]",
        r"difficult\s*to\s*(?:cancel|unsubscribe|leave|exit)",
        r"(?:how\s*to\s*cancel|cancellation\s*policy)",
        r"(?:auto[- ]?renew|automatic\s*renewal)",
        r"(?:no\s*commitment|no\s*contract)\s*required",  # often tricky
        r"(?:pause|freeze)\s*(?:instead\s*of\s*)?cancel",
        r"are\s*you\s*sure\s*you\s*want\s*to\s*cancel",
        r"(?:before\s*you\s*go|wait[,!]?\s*don[''']?t\s*(?:go|cancel|leave))",
        r"(?:lose|losing)\s*(?:access|your|all\s*your)\s*(?:data|benefits|savings)",
        r"(?:what\s*happens\s*(?:if|when)\s*you\s*cancel)",
    ],
}

# Severity for each pattern type
PATTERN_SEVERITY = {
    "confirmshaming": "high",
    "forced_action":  "high",
    "hidden_costs":   "high",
    "roach_motel":    "high",
    "urgency":        "medium",
    "scarcity":       "medium",
    "misdirection":   "medium",
    "preselection":   "low",
}

# Description templates
PATTERN_DESCRIPTIONS = {
    "confirmshaming": "Uses guilt-inducing language to shame users into accepting an offer",
    "scarcity":       "Creates artificial scarcity to pressure decision-making",
    "urgency":        "Creates false urgency to rush the user into acting quickly",
    "hidden_costs":   "Potentially hides fees, taxes, or costs until late in the process",
    "forced_action":  "Forces users to take actions they may not want (e.g. sign up to continue)",
    "preselection":   "Pre-selects options that benefit the company without clear user consent",
    "misdirection":   "Uses misleading design or language to confuse or trick users",
    "roach_motel":    "Makes it easy to subscribe but hard to cancel or leave",
}


def _rule_based_detect_full_image(
    full_text: str,
    image_shape: tuple,
    request_id: str,
) -> List[Dict[str, Any]]:
    """
    Comprehensive rule-based dark pattern detection on full-image OCR text.

    Runs all DARK_PATTERN_RULES against the full extracted text.
    Returns one detection per matched pattern type (deduped by type).
    """
    if not full_text or not full_text.strip():
        return []

    h, w = image_shape[:2]
    text_lower = full_text.lower()
    detections: List[Dict[str, Any]] = []
    seen_patterns: set = set()

    for pattern_type, regexes in DARK_PATTERN_RULES.items():
        if pattern_type in seen_patterns:
            continue

        for raw_regex in regexes:
            try:
                m = re.search(raw_regex, text_lower, re.IGNORECASE)
            except re.error:
                continue

            if m:
                matched_text = full_text[m.start():m.end()]
                # Pick a representative bounding box (center strip of the image)
                y_pos = h // 3
                detections.append({
                    "dark_pattern":   pattern_type,
                    "confidence":     0.82,
                    "ui_element":     "text_region",
                    "description":    f"{PATTERN_DESCRIPTIONS.get(pattern_type, 'Suspicious UI pattern')} — matched: \"{matched_text[:120]}\"",
                    "severity":       PATTERN_SEVERITY.get(pattern_type, "medium"),
                    "extracted_text": matched_text[:200],
                    "location":       {"x": 0, "y": y_pos, "width": w, "height": h // 4},
                })
                seen_patterns.add(pattern_type)
                logger.info(
                    f"  [{request_id}] ✅ Rule match '{pattern_type}' ← regex '{raw_regex}' on: \"{matched_text[:60]}\""
                )
                break   # one detection per pattern type is enough

    logger.info(f"  [{request_id}] Rule-based scan: {len(detections)} pattern(s) found in OCR text")
    return detections


# ── Gemini helper ──────────────────────────────────────────────────────────────

def _call_gemini_vision(image_path: str, api_key: str, request_id: str) -> List[Dict[str, Any]]:
    """
    Call Google Gemini Vision API to detect dark patterns in an image.
    Returns a list of detection dicts compatible with the rest of the pipeline.
    Falls back to empty list on any error.
    """
    try:
        import google.generativeai as genai
        import base64, json, re

        logger.info(f"  [{request_id}] 🔮 Calling Gemini Vision API…")

        genai.configure(api_key=api_key)
        model = genai.GenerativeModel("gemini-1.5-flash")

        with open(image_path, "rb") as f:
            image_bytes = f.read()
        b64 = base64.b64encode(image_bytes).decode()

        ext = Path(image_path).suffix.lower().lstrip(".")
        mime = {"jpg": "image/jpeg", "jpeg": "image/jpeg", "png": "image/png",
                "webp": "image/webp", "gif": "image/gif"}.get(ext, "image/png")

        prompt = """You are a UX expert specialising in detecting dark patterns.
Analyse this UI screenshot and return ONLY a JSON array of detected dark patterns.

Each item must have exactly these keys:
  "dark_pattern": one of confirmshaming|forced_action|misdirection|scarcity|urgency|hidden_costs|preselection|roach_motel|none
  "confidence": float 0.0-1.0
  "ui_element": short label e.g. "button", "popup", "banner", "checkbox"
  "description": one sentence explaining why this is a dark pattern
  "severity": "high" | "medium" | "low"
  "extracted_text": the exact text from the element, or ""
  "location": {"x": 0, "y": 0, "width": 0, "height": 0}

Return [] if no dark patterns are found.
Return ONLY the JSON array, no markdown, no explanation."""

        response = model.generate_content([
            {"mime_type": mime, "data": b64},
            prompt,
        ])

        raw = response.text.strip()
        raw = re.sub(r"^```(?:json)?\s*", "", raw)
        raw = re.sub(r"\s*```$", "", raw)

        detections = json.loads(raw)
        if not isinstance(detections, list):
            detections = []

        logger.info(f"  [{request_id}] Gemini returned {len(detections)} detection(s)")
        return detections

    except Exception as exc:
        logger.warning(f"  [{request_id}] Gemini Vision failed: {exc} — falling back to local pipeline")
        return []


# ── Orchestrator ───────────────────────────────────────────────────────────────

class AnalysisOrchestrator:
    """
    Stateless analysis orchestrator.
    Models are loaded once; all per-request state is local to each method call.
    """

    def __init__(
        self,
        yolo_model_path: str,
        nlp_model_name: str,
        confidence_threshold: float = 0.25,
        ocr_languages: List[str] = None,
        ocr_gpu: bool = False,
        google_api_key: str = "",
    ):
        self.vision_model  = VisionModel(yolo_model_path, confidence_threshold)
        self.nlp_model     = NLPModel(nlp_model_name)
        self.ocr_service   = OCRService(ocr_languages, ocr_gpu)
        self.fusion        = MultiModalFusion()
        self.detector      = DarkPatternDetector(
            self.vision_model, self.nlp_model, self.ocr_service, self.fusion
        )
        self.google_api_key   = google_api_key.strip()
        self.models_loaded    = False
        logger.info("AnalysisOrchestrator created (models not yet loaded)")

    # ── Model loading ──────────────────────────────────────────────────────────

    def load_models(self) -> None:
        if self.models_loaded:
            return
        logger.info("Loading AI models…")

        try:
            logger.info("  [1/3] YOLOv8 vision model…")
            self.vision_model.load_model()
            logger.info("  ✅ Vision model OK")
        except Exception as e:
            logger.error(f"  ❌ Vision model FAILED: {e}")
            raise

        try:
            logger.info("  [2/3] NLP / zero-shot model…")
            self.nlp_model.load_model()
            logger.info("  ✅ NLP model OK")
        except Exception as e:
            logger.warning(f"  ⚠️  NLP model failed (rule-based fallback active): {e}")

        try:
            logger.info("  [3/3] EasyOCR reader…")
            self.ocr_service.load_reader()
            logger.info("  ✅ OCR reader OK")
        except Exception as e:
            logger.error(f"  ❌ OCR reader FAILED: {e}")
            raise

        self.models_loaded = True
        logger.info("All models loaded ✅")
        if self.google_api_key:
            logger.info("  🔑 Google Gemini Vision: ENABLED")
        else:
            logger.info("  ℹ️  Google Gemini Vision: DISABLED (no GOOGLE_API_KEY)")

    # ── Core detection (CPU-bound, runs in thread pool) ────────────────────────

    def _detect_sync(self, image: np.ndarray, request_id: str) -> List[Dict[str, Any]]:
        """
        Run the full local detection pipeline on a numpy image array.

        Pipeline order:
          1. Full-image OCR  → extract ALL text from the screenshot
          2. Extended rule-based scan  (DARK_PATTERN_RULES)
          3. NLP zero-shot on text chunks if rule-based found nothing
          4. (YOLO path skipped: pretrained yolov8n detects generic objects, not UI)

        Falls back to [] on error.
        """
        logger.info(f"  [{request_id}] _detect_sync START (image shape: {image.shape})")

        try:
            # ── Step 1: Full-image OCR ─────────────────────────────────────
            logger.info(f"  [{request_id}] Running full-image OCR…")
            full_text = self.ocr_service.get_full_text(image)

            logger.info(f"  [{request_id}] OCR extracted {len(full_text)} chars")
            if full_text:
                logger.debug(f"  [{request_id}] OCR preview: {full_text[:400]}")

            # ── Step 2: Extended rule-based detection ──────────────────────
            rule_detections = _rule_based_detect_full_image(
                full_text, image.shape, request_id
            )

            if rule_detections:
                logger.info(
                    f"  [{request_id}] Extended rules → {len(rule_detections)} detection(s)"
                )
                return rule_detections

            # ── Step 3: NLP zero-shot fallback on text chunks ──────────────
            if not full_text or not full_text.strip():
                logger.info(f"  [{request_id}] No text found — 0 detections")
                return []

            logger.info(f"  [{request_id}] Rules found nothing. Trying NLP zero-shot on text chunks…")
            chunks = self._chunk_text(full_text, max_chars=300)
            h, w   = image.shape[:2]
            nlp_detections: List[Dict[str, Any]] = []
            seen: set = set()

            for i, chunk in enumerate(chunks):
                nlp_result = self.nlp_model.analyze_text(chunk)
                pattern    = nlp_result.get("dark_pattern", "none")
                confidence = float(nlp_result.get("confidence", 0.0))

                logger.debug(
                    f"  [{request_id}] NLP chunk {i}: '{chunk[:60]}…' "
                    f"→ {pattern} ({confidence:.2f})"
                )

                if pattern == "none" or confidence < 0.30 or pattern in seen:
                    continue

                seen.add(pattern)
                region_h = max(1, h // max(len(chunks), 1))
                nlp_detections.append({
                    "dark_pattern":   pattern,
                    "confidence":     round(confidence, 3),
                    "ui_element":     "text_region",
                    "description":    self._describe(pattern, chunk),
                    "severity":       self._severity(pattern),
                    "extracted_text": chunk[:200],
                    "location":       {"x": 0, "y": i * region_h, "width": w, "height": region_h},
                })

            logger.info(
                f"  [{request_id}] NLP zero-shot → {len(nlp_detections)} detection(s)"
            )
            return nlp_detections

        except Exception as exc:
            logger.error(f"  [{request_id}] _detect_sync ERROR: {exc}", exc_info=True)
            return []

    # ── Static helpers ─────────────────────────────────────────────────────────

    @staticmethod
    def _chunk_text(text: str, max_chars: int = 300) -> List[str]:
        sentences = re.split(r"(?<=[.!?\n])\s+", text.strip())
        chunks, buf = [], ""
        for s in sentences:
            if len(buf) + len(s) + 1 <= max_chars:
                buf = (buf + " " + s).strip()
            else:
                if buf:
                    chunks.append(buf)
                buf = s[:max_chars]
        if buf:
            chunks.append(buf)
        return chunks or [text[:max_chars]]

    @staticmethod
    def _describe(pattern: str, text: str) -> str:
        base    = PATTERN_DESCRIPTIONS.get(pattern, "Suspicious dark-pattern language detected")
        snippet = text[:100] + ("…" if len(text) > 100 else "")
        return f'{base} — "{snippet}"'

    @staticmethod
    def _severity(pattern: str) -> str:
        return PATTERN_SEVERITY.get(pattern, "low")

    @staticmethod
    def _to_detection_objects(raw: List[Dict[str, Any]]) -> List[DarkPatternDetection]:
        """Convert raw dicts → typed DarkPatternDetection objects."""
        objects = []
        for det in raw:
            loc = det.get("location", {})
            bbox = BoundingBox(
                x=int(loc.get("x", 0)),
                y=int(loc.get("y", 0)),
                width=int(loc.get("width", 0)),
                height=int(loc.get("height", 0)),
            ) if isinstance(loc, dict) else loc
            objects.append(DarkPatternDetection(
                dark_pattern   = det.get("dark_pattern", "none"),
                confidence     = float(det.get("confidence", 0.0)),
                ui_element     = str(det.get("ui_element", "unknown")),
                description    = str(det.get("description", "")),
                location       = bbox,
                extracted_text = det.get("extracted_text") or None,
                severity       = str(det.get("severity", "low")),
            ))
        return objects

    # ── Public async API (one method = one HTTP request, fully independent) ────

    async def analyze_image_to_result(
        self,
        image_path: str,
        image_name: str,
        output_dir: Optional[str] = None,
        request_id: str = "?",
    ) -> ImageResult:
        """
        Analyse one image file.
        • Reads from disk every time (never reuses a previous numpy array).
        • Detection pipeline is called fresh for every invocation.
        • If Gemini is configured, it is tried first; local pipeline is the fallback.
        """
        if not self.models_loaded:
            self.load_models()

        logger.info(f"  [{request_id}] Loading image from disk: {image_path}")
        image = cv2.imread(image_path)

        if image is None:
            logger.error(f"  [{request_id}] cv2.imread returned None for '{image_path}'")
            return ImageResult(image_name=image_name, total_patterns=0, patterns=[])

        logger.info(f"  [{request_id}] Image shape: {image.shape}  dtype: {image.dtype}")

        raw_detections: List[Dict[str, Any]] = []

        # ── Try Gemini first ────────────────────────────────────────────────
        if self.google_api_key:
            loop = asyncio.get_event_loop()
            raw_detections = await loop.run_in_executor(
                _executor,
                _call_gemini_vision,
                image_path,
                self.google_api_key,
                request_id,
            )

        # ── Local OCR + rule-based + NLP pipeline ──────────────────────────
        if not raw_detections:
            logger.info(f"  [{request_id}] Running local OCR+rules+NLP pipeline…")
            loop = asyncio.get_event_loop()
            raw_detections = await loop.run_in_executor(
                _executor,
                self._detect_sync,
                image,
                request_id,
            )

        logger.info(f"  [{request_id}] Total raw detections: {len(raw_detections)}")

        detection_objects = self._to_detection_objects(raw_detections)

        # Annotated image (optional, best-effort)
        if output_dir and detection_objects:
            try:
                out_path  = Path(output_dir) / f"annotated_{Path(image_path).name}"
                annotated = draw_bounding_boxes(image, raw_detections)
                save_image(annotated, str(out_path))
                logger.info(f"  [{request_id}] Annotated image: {out_path}")
            except Exception as exc:
                logger.warning(f"  [{request_id}] Could not save annotated image: {exc}")

        return ImageResult(
            image_name     = image_name,
            total_patterns = len(detection_objects),
            patterns       = detection_objects,
        )

    async def analyze_url_to_response(
        self,
        url: str,
        output_dir: Optional[str] = None,
        request_id: str = "?",
    ) -> MultiAnalysisResponse:
        """Analyse a URL — fresh screenshot + detection per call."""
        from urllib.parse import urlparse
        import numpy as np

        start  = _time.perf_counter()
        parsed = urlparse(url)
        domain = parsed.netloc or url

        if not self.models_loaded:
            self.load_models()

        image: Optional[np.ndarray]           = None
        page_title: Optional[str]             = None
        extracted_text_preview: Optional[str] = None

        # ── Scraper (playwright) ───────────────────────────────────────────
        try:
            from .scraper import WebScraper
            async with WebScraper() as scraper:
                ss_path = None
                if output_dir:
                    Path(output_dir).mkdir(parents=True, exist_ok=True)
                    ss_path = str(Path(output_dir) / f"screenshot_{request_id}.png")

                result = await scraper.analyze_url(url, ss_path)
                if result.get("success"):
                    nparr  = np.frombuffer(result["screenshot"], np.uint8)
                    image  = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
                    page_title = result.get("page_title") or result.get("title")
                    extracted_text_preview = (result.get("text") or "")[:500] or None
                    logger.info(f"  [{request_id}] Scraper screenshot: {image.shape if image is not None else 'None'}")
        except Exception as e:
            logger.warning(f"  [{request_id}] Scraper failed: {e}")

        # ── Selenium fallback ──────────────────────────────────────────────
        if image is None:
            image = await self._fallback_url_screenshot(url, output_dir, request_id)

        raw_detections: List[Dict[str, Any]] = []

        if image is not None:
            # Try Gemini first (if screenshot was saved to disk)
            if self.google_api_key and output_dir:
                ss_path_for_gemini = str(Path(output_dir) / f"screenshot_{request_id}.png")
                if Path(ss_path_for_gemini).exists():
                    loop = asyncio.get_event_loop()
                    raw_detections = await loop.run_in_executor(
                        _executor,
                        _call_gemini_vision,
                        ss_path_for_gemini,
                        self.google_api_key,
                        request_id,
                    )

            if not raw_detections:
                loop = asyncio.get_event_loop()
                raw_detections = await loop.run_in_executor(
                    _executor, self._detect_sync, image, request_id
                )
        else:
            logger.warning(f"  [{request_id}] No screenshot available — 0 detections")

        detection_objects = self._to_detection_objects(raw_detections)

        total = len(detection_objects)
        if   total == 0: risk_score, risk_value = "Low",      0.0
        elif total <= 2: risk_score, risk_value = "Medium",   0.4
        elif total <= 5: risk_score, risk_value = "High",     0.7
        else:            risk_score, risk_value = "Critical", 0.95

        return MultiAnalysisResponse(
            success                = True,
            source                 = "url",
            total_images           = 1,
            results                = [ImageResult(
                image_name     = domain,
                total_patterns = total,
                patterns       = detection_objects,
            )],
            processing_time        = round(_time.perf_counter() - start, 2),
            url                    = url,
            domain                 = domain,
            page_title             = page_title,
            risk_score             = risk_score,
            risk_score_value       = risk_value,
            extracted_text_preview = extracted_text_preview,
        )

    async def _fallback_url_screenshot(
        self, url: str, output_dir: Optional[str], request_id: str
    ) -> Optional[np.ndarray]:
        try:
            from selenium import webdriver
            from selenium.webdriver.chrome.options import Options
            import time as t

            logger.info(f"  [{request_id}] Selenium fallback screenshot…")
            opts = Options()
            for arg in ["--headless", "--no-sandbox", "--disable-dev-shm-usage",
                        "--window-size=1920,1080"]:
                opts.add_argument(arg)

            driver = webdriver.Chrome(options=opts)
            driver.get(url)
            t.sleep(3)
            raw = driver.get_screenshot_as_png()
            driver.quit()

            nparr = np.frombuffer(raw, np.uint8)
            return cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        except Exception as exc:
            logger.warning(f"  [{request_id}] Selenium also failed: {exc}")
            return None

    # ── Legacy shim ───────────────────────────────────────────────────────────
    async def analyze_image(self, image_path: str, output_dir: Optional[str] = None) -> AnalysisResponse:
        result = await self.analyze_image_to_result(image_path, Path(image_path).name, output_dir)
        return AnalysisResponse(
            success=True, image_analyzed=result.image_name,
            detections=result.patterns, total_patterns=result.total_patterns,
        )

    def unload_models(self) -> None:
        self.vision_model.unload_model()
        self.nlp_model.unload_model()
        self.ocr_service.unload_reader()
        self.models_loaded = False
        logger.info("All models unloaded")
