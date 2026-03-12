"""Response schemas for API endpoints.

Shapes here MUST match the TypeScript types in frontend/src/lib/types.ts:
  - MultiAnalysisResponse  (top-level response for both upload and URL)
  - ImageResult            (per-image / per-URL result)
  - DarkPatternDetection   (individual pattern hit)
  - BoundingBox
"""

from pydantic import BaseModel, Field
from typing import List, Optional
from enum import Enum


class DarkPatternType(str, Enum):
    """Enumeration of dark pattern types."""
    CONFIRMSHAMING = "confirmshaming"
    FORCED_ACTION  = "forced_action"
    MISDIRECTION   = "misdirection"
    SCARCITY       = "scarcity"
    URGENCY        = "urgency"
    HIDDEN_COSTS   = "hidden_costs"
    PRESELECTION   = "preselection"
    ROACH_MOTEL    = "roach_motel"
    NONE           = "none"


class BoundingBox(BaseModel):
    """Bounding box coordinates for a detected UI element."""
    x: int = Field(0, description="X coordinate of top-left corner")
    y: int = Field(0, description="Y coordinate of top-left corner")
    width: int  = Field(0, description="Width of bounding box")
    height: int = Field(0, description="Height of bounding box")


class DarkPatternDetection(BaseModel):
    """Individual dark pattern detection result (matches TS DarkPatternDetection)."""
    dark_pattern:   DarkPatternType = Field(..., description="Type of dark pattern")
    confidence:     float           = Field(..., ge=0.0, le=1.0)
    ui_element:     str             = Field(..., description="button / popup / banner …")
    description:    str             = Field(..., description="Human-readable explanation")
    location:       BoundingBox     = Field(default_factory=BoundingBox)
    extracted_text: Optional[str]   = Field(None)
    severity:       str             = Field("low", description="low | medium | high")


class ImageResult(BaseModel):
    """Per-image result (matches TS ImageResult)."""
    image_name:     str                     = Field(..., description="File name or URL")
    total_patterns: int                     = Field(0)
    patterns:       List[DarkPatternDetection] = Field(default_factory=list)


class MultiAnalysisResponse(BaseModel):
    """
    Unified response for both upload and URL analysis.
    Matches frontend MultiAnalysisResponse in types.ts exactly.
    """
    success:        bool             = Field(True)
    source:         str              = Field("upload", description="'upload' or 'url'")
    total_images:   int              = Field(1)
    results:        List[ImageResult] = Field(default_factory=list)
    processing_time: float           = Field(0.0)

    # URL-only fields (null for upload mode)
    url:                     Optional[str]   = Field(None)
    domain:                  Optional[str]   = Field(None)
    page_title:              Optional[str]   = Field(None)
    risk_score:              Optional[str]   = Field(None, description="Low|Medium|High|Critical")
    risk_score_value:        Optional[float] = Field(None)
    extracted_text_preview:  Optional[str]   = Field(None)


# ── Legacy single-image response (kept for backward compat, not used in routes) ─

class AnalysisResponse(BaseModel):
    """Single-image analysis response (legacy, kept for backward compat)."""
    success:               bool                        = True
    image_analyzed:        str                         = ""
    detections:            List[DarkPatternDetection]  = Field(default_factory=list)
    total_patterns:        int                         = 0
    processing_time:       float                       = 0.0
    annotated_image_path:  Optional[str]               = None


class HealthResponse(BaseModel):
    """Health check response."""
    status:        str  = Field(..., description="Service status")
    version:       str  = Field(..., description="API version")
    models_loaded: bool = Field(..., description="Whether AI models are loaded")


class ErrorResponse(BaseModel):
    """Error response schema."""
    success: bool           = False
    error:   str            = Field(..., description="Error message")
    detail:  Optional[str]  = None
