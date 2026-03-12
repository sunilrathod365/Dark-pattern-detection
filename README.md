# 🔍 Dark Pattern Detector

> **B.Tech Major Project** — An AI-powered full-stack web application that automatically detects manipulative UI/UX dark patterns in website screenshots and live URLs using Computer Vision, OCR, NLP, and optional Google Gemini Vision AI.

---

## 📋 Table of Contents

1. [What Are Dark Patterns?](#what-are-dark-patterns)
2. [Project Overview](#project-overview)
3. [Architecture Diagram](#architecture-diagram)
4. [Tech Stack](#tech-stack)
5. [Project Structure](#project-structure)
6. [Backend — Detailed Explanation](#backend--detailed-explanation)
   - [Entry Point: main.py](#entry-point-mainpy)
   - [Configuration: config.py](#configuration-configpy)
   - [API Routes: routes.py](#api-routes-routespy)
   - [Analysis Orchestrator: analyzer.py](#analysis-orchestrator-analyzerpy)
   - [Vision Model: vision_model.py](#vision-model-vision_modelpy)
   - [NLP Model: nlp_model.py](#nlp-model-nlp_modelpy)
   - [OCR Service: ocr.py](#ocr-service-ocrpy)
   - [Detector: detector.py](#detector-detectorpy)
   - [Fusion: fusion.py](#fusion-fusionpy)
   - [Response Schemas: responses.py](#response-schemas-responsespy)
7. [Frontend — Detailed Explanation](#frontend--detailed-explanation)
   - [Landing Page: page.tsx](#landing-page-pagetsx)
   - [Analyze Page: analyze/page.tsx](#analyze-page-analyzepagetsx)
   - [UploadZone Component](#uploadzone-component)
   - [URLInput Component](#urlinput-component)
   - [ResultsViewer Component](#resultsviewer-component)
   - [PatternCard Component](#patterncard-component)
   - [GraphReport Component](#graphreport-component)
   - [Dashboard Component](#dashboard-component)
   - [API Client: api.ts](#api-client-apits)
   - [TypeScript Types: types.ts](#typescript-types-typests)
8. [Detection Pipeline — How It Works](#detection-pipeline--how-it-works)
9. [Supported Dark Pattern Types](#supported-dark-pattern-types)
10. [API Endpoints](#api-endpoints)
11. [Advanced Features](#advanced-features)
12. [How to Run the Application](#how-to-run-the-application)
13. [Environment Variables](#environment-variables)
14. [Troubleshooting](#troubleshooting)

---

## What Are Dark Patterns?

**Dark patterns** are manipulative UI/UX design techniques used by websites and apps to trick users into doing things they didn't intend — like signing up for subscriptions, sharing more personal data, or spending more money.

This project automatically detects **8 categories** of dark patterns:

| Pattern | Severity | Description |
|---------|----------|-------------|
| 😔 **Confirmshaming** | 🔴 High | Guilt-tripping decline buttons ("No thanks, I hate saving money") |
| 🔒 **Forced Action** | 🔴 High | Requiring sign-up to access content, mandatory fields |
| 💰 **Hidden Costs** | 🔴 High | Surprise fees, taxes, auto-renewals added late in checkout |
| 🪤 **Roach Motel** | 🔴 High | Easy to sign up, very hard to cancel or unsubscribe |
| ⏰ **Scarcity** | 🟡 Medium | Fake "only 3 left!" stock warnings to pressure purchase |
| ⚡ **Urgency** | 🟡 Medium | Countdown timers, "Flash Sale ends tonight!" pressure |
| 🎯 **Misdirection** | 🟡 Medium | "Recommended" upsells, misleading prize claims |
| ☑️ **Preselection** | 🟢 Low | Pre-ticked newsletter opt-ins, default opt-ins |

---

## Project Overview

```
User uploads screenshot  ──→  Backend OCR  ──→  Rule-Based + NLP Analysis  ──→  Pattern Results
User enters URL          ──→  Web scraper takes screenshot  ──→  Same analysis pipeline
```

**Two analysis modes:**
1. **Upload Mode** — User uploads one or more UI screenshots (PNG/JPG/WEBP) directly
2. **URL Mode** — User enters a live website URL; the system takes a screenshot automatically

**Output for each analysis:**
- List of detected dark patterns with type, severity, confidence score
- Extracted text that triggered the detection
- Bounding box location in the image
- Interactive charts (bar chart + pie chart)
- Risk score (URL mode only): Low / Medium / High / Critical

---

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────┐
│                     FRONTEND (Next.js)                   │
│                                                          │
│  Landing Page ──→ /analyze page                          │
│                      │                                   │
│           ┌──────────┴──────────┐                        │
│      Upload Mode          URL Mode                       │
│      (UploadZone)         (URLInput)                     │
│           │                    │                         │
│           └──────────┬─────────┘                         │
│               API Client (axios)                         │
│               api.ts → types.ts                          │
└───────────────────┬─────────────────────────────────────┘
                    │  HTTP (multipart/form-data or JSON)
                    ▼
┌─────────────────────────────────────────────────────────┐
│                   BACKEND (FastAPI)                      │
│                                                          │
│   main.py (app setup, CORS, lifespan)                   │
│       │                                                  │
│   routes.py                                             │
│   ├── POST /api/analyze/upload                          │
│   ├── POST /api/analyze/url                             │
│   ├── GET  /api/health                                  │
│   └── GET  /api/patterns                                │
│       │                                                  │
│   analyzer.py (AnalysisOrchestrator)                    │
│   ├── [1] Try Google Gemini Vision API (if key set)     │
│   ├── [2] Full-image EasyOCR text extraction            │
│   ├── [3] Extended Rule-Based Detection (100+ regexes)  │
│   └── [4] NLP Zero-Shot Classification (fallback)       │
│       │                                                  │
│   ┌───┴──────────────────────┐                          │
│   vision_model.py            nlp_model.py               │
│   (YOLOv8 — UI elements)    (HuggingFace / regex)       │
│                              ocr.py (EasyOCR)            │
│                              fusion.py (score weighting) │
└─────────────────────────────────────────────────────────┘
```

---

## Tech Stack

### Backend
| Technology | Purpose |
|-----------|---------|
| **FastAPI** | High-performance async REST API framework |
| **Python 3.10+** | Core language |
| **Uvicorn** | ASGI server for FastAPI |
| **Pydantic v2** | Data validation and response schemas |
| **YOLOv8 (Ultralytics)** | Computer vision model for UI element detection |
| **EasyOCR** | Optical Character Recognition — extracts text from screenshots |
| **HuggingFace Transformers** | Zero-shot NLP classification (optional) |
| **Google Gemini Vision API** | Advanced multimodal AI detection (optional) |
| **OpenCV (cv2)** | Image preprocessing and manipulation |
| **NumPy** | Numerical operations on image arrays |
| **Selenium** | Fallback browser automation for URL screenshots |
| **Playwright** | Primary browser automation for URL screenshots |
| **python-dotenv** | Loads `.env` configuration |

### Frontend
| Technology | Purpose |
|-----------|---------|
| **Next.js 14** | React framework with App Router |
| **React 18** | UI component library |
| **TypeScript** | Type-safe JavaScript |
| **Tailwind CSS** | Utility-first CSS styling |
| **Recharts** | Interactive charts (bar + pie charts) |
| **Axios** | HTTP client for backend API calls |

---

## Project Structure

```
dark patterns in UIUX/
│
├── backend/                          # FastAPI backend
│   ├── app/
│   │   ├── main.py                   # App entry point, CORS, lifespan
│   │   ├── config.py                 # Settings loaded from .env
│   │   │
│   │   ├── api/
│   │   │   └── routes.py             # All API endpoint definitions
│   │   │
│   │   ├── models/
│   │   │   ├── vision_model.py       # YOLOv8 wrapper for UI detection
│   │   │   ├── nlp_model.py          # NLP/regex dark pattern classifier
│   │   │   └── fusion.py             # Combines vision + NLP scores
│   │   │
│   │   ├── services/
│   │   │   ├── analyzer.py           # Main orchestrator — ties everything together
│   │   │   ├── detector.py           # YOLO→OCR→NLP pipeline coordinator
│   │   │   ├── ocr.py                # EasyOCR service wrapper
│   │   │   └── scraper.py            # Playwright web scraper for URLs
│   │   │
│   │   ├── schemas/
│   │   │   └── responses.py          # Pydantic response models
│   │   │
│   │   └── utils/
│   │       └── image_utils.py        # Bounding box annotation helpers
│   │
│   ├── requirements.txt              # Python dependencies
│   └── .env                          # Environment variables (create this!)
│
├── frontend/                         # Next.js frontend
│   ├── src/
│   │   ├── app/
│   │   │   ├── page.tsx              # Landing page (home)
│   │   │   ├── analyze/
│   │   │   │   └── page.tsx          # Main analysis page
│   │   │   └── layout.tsx            # Root layout
│   │   │
│   │   ├── components/
│   │   │   ├── UploadZone.tsx        # Drag-and-drop image uploader
│   │   │   ├── URLInput.tsx          # URL input form
│   │   │   ├── ResultsViewer.tsx     # Displays analysis results
│   │   │   ├── PatternCard.tsx       # Individual detection card
│   │   │   ├── GraphReport.tsx       # Bar + pie charts visualizations
│   │   │   ├── Dashboard.tsx         # Pattern statistics dashboard
│   │   │   └── ui/
│   │   │       ├── Button.tsx        # Reusable button component
│   │   │       ├── Card.tsx          # Reusable card container
│   │   │       └── Badge.tsx         # Severity badge component
│   │   │
│   │   └── lib/
│   │       ├── api.ts                # Axios API client
│   │       ├── types.ts              # TypeScript type definitions
│   │       └── utils.ts              # Helper functions (formatting, icons)
│   │
│   ├── package.json
│   └── tailwind.config.ts
│
├── docker-compose.yml                # Docker deployment
├── API_DOCS.md                       # API reference documentation
├── QUICKSTART.md                     # Quick setup guide
├── TROUBLESHOOTING.md                # Common issues and fixes
└── README.md                         # This file
```

---

## Backend — Detailed Explanation

### Entry Point: `main.py`

The application entry point. Sets up the entire FastAPI app:

```python
# Key responsibilities:
# 1. Creates FastAPI app instance with title, description, version
# 2. Configures CORS middleware (allows frontend at localhost:3000 to call backend)
# 3. Global exception handler — catches ALL unhandled errors, returns JSON 500 response
# 4. Lifespan context manager:
#    - STARTUP: Loads all AI models (YOLO, EasyOCR, NLP) into memory
#    - SHUTDOWN: Unloads models to free GPU/RAM
# 5. Includes router from routes.py with prefix "/api"
```

**Why lifespan?** Loading AI models (especially EasyOCR) takes 10–30 seconds. We load once at startup so every request is fast.

---

### Configuration: `config.py`

Uses Pydantic `BaseSettings` to load all settings from environment variables (`.env` file):

```python
class Settings(BaseSettings):
    # Server
    host: str = "0.0.0.0"
    port: int = 8000
    debug: bool = True

    # CORS — which frontend origins are allowed
    allowed_origins: str = "http://localhost:3000"

    # AI Models
    yolo_model_path: str = "yolov8n.pt"         # Path to YOLO model weights
    nlp_model_name: str = "facebook/bart-large-mnli"  # HuggingFace zero-shot model

    # Google Gemini (optional — leave empty to use local pipeline)
    google_api_key: str = ""

    # Detection tuning
    confidence_threshold: float = 0.25          # YOLO confidence threshold
    ocr_languages: List[str] = ["en"]           # Languages for OCR
    ocr_gpu: bool = False                       # Use GPU for OCR?
```

---

### API Routes: `routes.py`

Defines all four REST endpoints:

#### `GET /api/health`
Health check. Returns:
```json
{ "status": "healthy", "version": "2.0.0", "models_loaded": true }
```

#### `POST /api/analyze/upload`
Accepts: `multipart/form-data` with field `files` (one or more images)

**Flow:**
1. Generates a unique `request_id` (UUID) for tracing this request in logs
2. For each uploaded file:
   - Validates it is a real image (checks magic bytes, not just extension)
   - Saves to a temp file with unique name (prevents any cross-request data sharing)
   - Calls `service.analyze_image_to_result(image_path, image_name, ...)`
3. Aggregates all results into a `MultiAnalysisResponse`
4. Sets `Cache-Control: no-store` response headers
5. Cleans up temp files

#### `POST /api/analyze/url`
Accepts: `{"url": "https://example.com"}`

**Flow:**
1. Validates URL format
2. Calls `service.analyze_url_to_response(url, ...)`
3. Returns results including `risk_score`, `domain`, `page_title`

#### `GET /api/patterns`
Returns metadata about all 8 supported dark pattern types with descriptions and severity levels.

---

### Analysis Orchestrator: `analyzer.py`

The **brain** of the backend. The `AnalysisOrchestrator` class coordinates everything:

**Key design principles:**
- **Stateless per request** — no data is shared between different API calls
- **No caching** — every upload triggers a completely fresh pipeline
- Runs CPU-bound work in a `ThreadPoolExecutor` so the async FastAPI event loop stays responsive

**Detection pipeline for each image:**

```
STEP 1 — Google Gemini Vision API (if GOOGLE_API_KEY is set)
         → Sends image + prompt to Gemini 1.5 Flash
         → Gets back structured JSON list of detections
         → If any detections found → DONE

STEP 2 — Full-image OCR (EasyOCR)
         → Extracts ALL text visible in the screenshot

STEP 3 — Extended Rule-Based Detection
         → Runs 100+ regex patterns across all 8 dark pattern types
         → Returns one detection per matched pattern type
         → If any matches → DONE

STEP 4 — NLP Zero-Shot Classification (HuggingFace, if loaded)
         → Splits extracted text into chunks (300 chars each)
         → Runs each chunk through BART zero-shot classifier
         → Threshold: confidence > 0.30 to report a detection
```

**`DARK_PATTERN_RULES`** contains patterns like:
```python
"urgency": [
    r"limited\s*time\s*(?:offer|deal|only)?",
    r"flash\s*sale",
    r"\d+\s*(?:hours?|minutes?)\s*(?:left|remaining)",
    r"today\s*only",
    # ... 13 more patterns
],
"scarcity": [
    r"only\s*\d+\s*(?:left|remaining|in\s*stock)",
    r"\d+\s*people\s*viewing",
    # ... 11 more patterns
],
# + 6 more pattern types, 100+ total rules
```

---

### Vision Model: `vision_model.py`

Wraps **YOLOv8** (You Only Look Once, Version 8) by Ultralytics:

```
Input:  numpy image array (H × W × 3 BGR)
Output: List of UI element detections with bounding boxes and class labels
```

**UI element class mappings:**
```python
{
    0: "button", 1: "input_field", 2: "checkbox", 3: "dropdown",
    4: "modal", 5: "navigation", 6: "banner", 7: "popup",
    8: "form", 9: "link", 10: "image", 11: "text",
    12: "icon", 13: "container", 14: "header", 15: "footer"
}
```

> **Note:** The default model `yolov8n.pt` is COCO-trained (detects everyday objects). For best results with UI elements, you would need a custom-trained model. The pipeline works around this via OCR-first detection.

---

### NLP Model: `nlp_model.py`

Two-mode text classifier:

**Mode 1: Zero-Shot Classification (if HuggingFace model loads)**
- Uses `facebook/bart-large-mnli` (or configured alternative)
- Classifies text chunks against candidate labels like "urgency dark pattern", "scarcity pressure tactic", etc.
- Returns pattern type + confidence score

**Mode 2: Rule-Based Regex (always available as fallback)**
- `DARK_PATTERN_INDICATORS` dict with regex patterns for all 8 types
- Fast and deterministic — no model loading required
- Pattern matching with `re.search()` case-insensitively

```python
def analyze_text(self, text: str) -> Dict:
    # Try zero-shot first
    if self.zero_shot_classifier:
        return self._zero_shot_classify(text)
    # Fallback to regex rules
    return self._rule_based_classify(text)
```

---

### OCR Service: `ocr.py`

Wraps **EasyOCR** for text extraction:

```python
class OCRService:
    def get_full_text(self, image: np.ndarray) -> str:
        """Extract ALL text from the entire image as one string."""
        results = self.reader.readtext(image)
        return " ".join([text for _, text, conf in results if conf > 0.3])

    def extract_text_from_region(self, image, bbox) -> str:
        """Extract text from a specific bounding box region."""
        x, y, w, h = bbox
        region = image[y:y+h, x:x+w]
        return self.get_full_text(region)
```

**Why EasyOCR?**
- Works without internet (fully local)
- Supports 80+ languages
- Good accuracy on UI text, buttons, labels
- GPU acceleration available (`ocr_gpu: true` in config)

---

### Detector: `detector.py`

The `DarkPatternDetector` chains YOLO → OCR → NLP → Fusion:

```
1. vision_model.detect_ui_elements(image)  → list of UI bounding boxes
2. For each element:
   ocr_service.extract_text_from_region()  → text string
3. nlp_model.analyze_text(text)            → pattern + confidence
4. fusion.combine(vision_signal, nlp_signal) → final weighted score
5. fusion.filter_low_confidence(results, threshold=0.4)
```

This is used as a **secondary pipeline** — the primary path in `analyzer.py` now uses full-image OCR + rules directly, which is more reliable when YOLO doesn't detect UI elements.

---

### Fusion: `fusion.py`

`MultiModalFusion` combines signals from vision and NLP:

```
final_confidence = (vision_confidence × 0.4) + (nlp_confidence × 0.6)
```

- NLP is weighted higher (0.6) because text analysis is more reliable for detecting manipulative language
- Vision score (0.4) helps when buttons/popups are visually identifiable
- Results below `threshold=0.4` are filtered out

---

### Response Schemas: `responses.py`

Pydantic models that define the exact JSON structure returned by the API:

```python
class DarkPatternDetection(BaseModel):
    dark_pattern:   DarkPatternType   # e.g. "urgency"
    confidence:     float             # 0.0 – 1.0
    ui_element:     str               # e.g. "button", "text_region"
    description:    str               # Human-readable explanation
    location:       BoundingBox       # x, y, width, height in pixels
    extracted_text: Optional[str]     # The actual text that triggered detection
    severity:       str               # "high" | "medium" | "low"

class MultiAnalysisResponse(BaseModel):
    success:         bool
    source:          str              # "upload" or "url"
    total_images:    int
    results:         List[ImageResult]
    processing_time: float            # Seconds
    # URL-only fields:
    url, domain, page_title, risk_score, risk_score_value, extracted_text_preview
```

---

## Frontend — Detailed Explanation

### Landing Page: `page.tsx`

The home page at `http://localhost:3000`. Features:
- Hero section with gradient headline "Detect Deceptive Design Using AI"
- **3 feature cards**: AI-Powered Detection, Detailed Analysis, Real-Time Results
- **8 pattern type grid** showing all supported dark patterns with severity badges
- Call-to-action button linking to `/analyze`
- Uses Tailwind animations (`animate-fade-in`)

---

### Analyze Page: `analyze/page.tsx`

The main analysis page at `http://localhost:3000/analyze`. This is the most complex component.

**State machine** with 4 states:
```
idle ──(start analysis)──→ analyzing ──(success)──→ done
                                       └────(error)──→ error
```

**Key state variables:**
```typescript
const [mode, setMode]         // 'upload' | 'url'
const [status, setStatus]     // 'idle' | 'analyzing' | 'done' | 'error'
const [results, setResults]   // MultiAnalysisResponse | null
const [analysisKey, setAnalysisKey]  // incremented to force component remounts
```

**Anti-caching with `key` props:**
```tsx
// Every new analysis gets a fresh key, forcing React to UNMOUNT and REMOUNT
// the component — completely clearing all internal state and preventing stale data
<UploadZone key={`uz-${analysisKey}`} onFilesSelect={handleFilesSelect} />
<ResultsViewer key={`rv-${analysisKey}`} results={results} />
```

**Analysis flow:**
```
User selects files/enters URL
  → status = 'analyzing'
  → apiClient.analyzeImages(files) or apiClient.analyzeURL(url)
  → Await response (up to 3 minutes timeout)
  → status = 'done', results = response data
  → ResultsViewer renders
```

---

### UploadZone Component

Located: `components/UploadZone.tsx`

Features:
- **Drag-and-drop** interface (handles `onDragOver`, `onDrop` events)
- **Click-to-browse** file picker
- **File validation**:
  - Only image types: `image/png`, `image/jpeg`, `image/webp`, `image/gif`
  - Max file size: 10MB per file
  - Shows error messages for invalid files
- **Preview list** of selected files with name and size
- Calls `onFilesSelect(files)` prop when valid files are ready

---

### URLInput Component

Located: `components/URLInput.tsx`

Features:
- Text input field for entering a website URL
- URL format validation (must start with `http://` or `https://`)
- "Analyze URL" submit button
- Calls `onURLSubmit(url)` prop on valid submission

---

### ResultsViewer Component

Located: `components/ResultsViewer.tsx`

Renders analysis results. Handles both upload and URL modes:

**Upload mode shows:**
- Summary banner: "X dark pattern(s) detected across Y image(s)"
- For each image: image preview + list of PatternCards
- GraphReport (charts) at the bottom

**URL mode shows:**
- Domain name, page title
- Risk score gauge (from GraphReport)
- List of PatternCards for detected patterns
- GraphReport with pie chart distribution

---

### PatternCard Component

Located: `components/PatternCard.tsx`

Renders one detected dark pattern:
- **Icon + pattern name** (e.g. ⚡ Urgency)
- **Severity badge** (HIGH / MEDIUM / LOW in color)
- **Description** of why this is a dark pattern
- **Extracted text** box (shows the exact text that triggered the detection)
- **Confidence bar** — visual progress bar 0–100%
- **Location info** — pixel coordinates in the original image

---

### GraphReport Component

Located: `components/GraphReport.tsx`

Renders two interactive charts using **Recharts**:

**Chart 1 — Bar Chart: "Dark Patterns per Image"**
- X-axis: image file names
- Y-axis: number of patterns detected
- Each bar is a different color
- Custom tooltip shows exact count on hover

**Chart 2 — Pie Chart: "Pattern Type Distribution"**
- Shows breakdown of which pattern types were found
- Donut style (innerRadius + outerRadius)
- Legend table with percentages on the right
- Custom tooltip with occurrence count

**Risk Gauge (URL mode only):**
- Color-coded block: 🟢 Low / 🟡 Medium / 🔴 High / 🚨 Critical
- Progress bar showing risk score 0–100
- Descriptive text explaining the risk level

---

### Dashboard Component

Located: `components/Dashboard.tsx`

Shows aggregate statistics across all analyses (if used):
- Total Analyses count
- Total Patterns Detected count
- Number of unique Pattern Types found
- Most Common pattern type

Includes a **Pattern Distribution** section with bar-style progress indicators for each pattern type.

---

### API Client: `api.ts`

Located: `lib/api.ts`

A singleton `APIClient` class wrapping Axios with:

**Anti-caching interceptors (applied to EVERY request):**
```typescript
config.params = { ...config.params, _t: Date.now() };      // Cache-bust URL param
config.headers['Cache-Control'] = 'no-cache, no-store';    // HTTP cache headers
config.headers['Pragma'] = 'no-cache';
```

**Request logging** in browser console — every request is numbered and logged.

**Three public methods:**
```typescript
apiClient.checkHealth()                // GET /api/health
apiClient.analyzeImages(files: File[]) // POST /api/analyze/upload (multipart)
apiClient.analyzeURL(url: string)      // POST /api/analyze/url (JSON)
apiClient.getPatternTypes()            // GET /api/patterns
```

**Timeout:** 180 seconds (3 minutes) — URL analysis with scraping can be slow.

> ⚠️ **Important:** Do NOT manually set `Content-Type` for `analyzeImages`. Axios automatically sets `multipart/form-data; boundary=...` with the correct boundary string. Setting it manually breaks file uploads.

---

### TypeScript Types: `types.ts`

Located: `lib/types.ts`

All TypeScript interfaces mirror the backend Pydantic schemas exactly:

```typescript
interface DarkPatternDetection {
    dark_pattern: DarkPatternType;   // 'urgency' | 'scarcity' | etc.
    confidence: number;              // 0.0 – 1.0
    ui_element: string;
    description: string;
    location: BoundingBox;           // { x, y, width, height }
    extracted_text?: string;
    severity: SeverityLevel;         // 'high' | 'medium' | 'low'
}

interface MultiAnalysisResponse {
    success: boolean;
    source: string;                  // 'upload' | 'url'
    total_images: number;
    results: ImageResult[];
    processing_time: number;
    url?: string | null;
    risk_score?: 'Low' | 'Medium' | 'High' | 'Critical' | null;
    // ...
}
```

---

## Detection Pipeline — How It Works

Here is the complete end-to-end flow for an **image upload**:

```
1. User drags image onto UploadZone
2. UploadZone validates: is it an image? Size < 10MB?
3. User clicks "Analyze" → analyze/page.tsx calls apiClient.analyzeImages(files)
4. Axios sends POST /api/analyze/upload with files as multipart/form-data
5. routes.py receives request:
   a. Generates request_id = UUID4
   b. Reads file bytes, validates image magic bytes
   c. Writes to temp file: /tmp/dpd_<request_id>_1.png
6. analyzer.py.analyze_image_to_result() is called:
   a. cv2.imread(temp_path) → numpy array
   b. IF GOOGLE_API_KEY configured:
      → encode image as base64
      → send to Gemini 1.5 Flash with detection prompt
      → parse JSON response → raw_detections list
   c. IF no Gemini or Gemini returns empty:
      → EasyOCR.readtext(image) → full_text string
      → Run 100+ regex rules against full_text
      → For each matching rule: create detection dict
      → IF no regex matches: try NLP zero-shot on text chunks
7. Convert raw dicts → DarkPatternDetection Pydantic objects
8. Build ImageResult(patterns=..., total_patterns=...)
9. Build MultiAnalysisResponse and return JSON
10. Frontend axios receives response → setResults(data)
11. ResultsViewer renders PatternCards + GraphReport charts
```

---

## Supported Dark Pattern Types

The system detects these patterns using **100+ regex rules** + optional AI:

### 🔴 HIGH SEVERITY

**😔 Confirmshaming** — Manipulates guilt
- Example: *"No thanks, I prefer paying full price"* as the decline link
- Example: *"No, I don't like saving money"*

**🔒 Forced Action** — Forces unwanted sign-ups
- Example: *"You must create an account to continue"*
- Example: *"Login required to view this content"*

**💰 Hidden Costs** — Surprise fees at checkout
- Example: *"Plus additional service fee: $9.99"*
- Example: *"Auto-renews annually. Taxes not included."*

**🪤 Roach Motel** — Hard to leave/cancel
- Example: *"Are you sure you want to cancel?"* (multiple confirmation dialogs)
- Example: *"Lose access to all your data and benefits"*

### 🟡 MEDIUM SEVERITY

**⏰ Scarcity** — Fake stock pressure
- Example: *"Only 3 left in stock!"*
- Example: *"47 people are viewing this right now"*

**⚡ Urgency** — False time pressure
- Example: *"Flash Sale — Today Only!"*
- Example: *"Offer expires in 02:14:33"*

**🎯 Misdirection** — Misleading emphasis
- Example: *"Most Popular" badge on expensive plan*
- Example: *"You've been selected — Claim your prize!"*

### 🟢 LOW SEVERITY

**☑️ Preselection** — Pre-ticked consent boxes
- Example: *"✓ Subscribe to newsletter (pre-selected)"*
- Example: *"Automatically enrolled in partner promotions"*

---

## API Endpoints

### `GET /api/health`
Health check endpoint.

**Response:**
```json
{
  "status": "healthy",
  "version": "2.0.0",
  "models_loaded": true
}
```

---

### `POST /api/analyze/upload`
Upload one or more UI screenshots for dark pattern analysis.

**Request:** `multipart/form-data`
- Field name: `files` (repeat for multiple files)
- Supported types: PNG, JPG, JPEG, WEBP, GIF
- Max size: 10MB per file

**Response:**
```json
{
  "success": true,
  "source": "upload",
  "total_images": 1,
  "results": [
    {
      "image_name": "screenshot.png",
      "total_patterns": 3,
      "patterns": [
        {
          "dark_pattern": "urgency",
          "confidence": 0.82,
          "ui_element": "text_region",
          "description": "Creates false urgency — matched: \"Flash Sale — Today Only!\"",
          "severity": "medium",
          "extracted_text": "Flash Sale — Today Only!",
          "location": { "x": 0, "y": 200, "width": 900, "height": 163 }
        }
      ]
    }
  ],
  "processing_time": 4.21
}
```

---

### `POST /api/analyze/url`
Analyze a live website URL.

**Request:**
```json
{ "url": "https://example.com" }
```

**Response** (same as upload + URL fields):
```json
{
  "success": true,
  "source": "url",
  "url": "https://example.com",
  "domain": "example.com",
  "page_title": "Example Website",
  "risk_score": "High",
  "risk_score_value": 0.7,
  "results": [...],
  "processing_time": 12.5
}
```

---

### `GET /api/patterns`
Returns all supported pattern types with metadata.

**Response:**
```json
{
  "patterns": {
    "urgency": {
      "name": "Urgency",
      "description": "Creates artificial time pressure...",
      "severity": "medium"
    }
  }
}
```

---

## Advanced Features

### 1. 🤖 Multi-Model Detection Pipeline
Three detection methods with automatic fallback:
1. **Google Gemini Vision** (most accurate — requires API key)
2. **Extended Rule Engine** (100+ regex patterns — always available)
3. **HuggingFace Zero-Shot NLP** (semantic understanding — optional)

### 2. 📊 Interactive Data Visualizations
- **Bar chart** — side-by-side comparison across multiple uploaded images
- **Donut pie chart** — breakdown of pattern type distribution
- **Risk Gauge** — color-coded severity meter for URL analysis
- All charts built with **Recharts** with custom hover tooltips

### 3. 🌐 Dual Analysis Mode
- **Screenshot Upload** — batch process multiple images at once
- **URL Analysis** — automatically takes a browser screenshot of any live website

### 4. 🔄 Stateless / No-Cache Design
- Each request is completely independent — no data reused from previous requests
- Frontend uses `key` props to force React to dismount/remount components
- API client appends `?_t=<timestamp>` to every request
- `Cache-Control: no-cache, no-store` headers on all responses
- Unique UUID `request_id` per upload for log tracing

### 5. 📝 Full Text Extraction (OCR)
- EasyOCR reads all visible text from screenshots
- Extracted text preserved in results as `extracted_text` field
- Text that triggered each detection is shown in the PatternCard

### 6. 🎯 Detailed Reporting Per Detection
Each detected pattern includes:
- Pattern type and human-readable name
- Confidence score with visual progress bar
- Severity level (High/Medium/Low)
- Exact text that triggered detection
- Pixel-level location coordinates

### 7. ✅ Multi-File Batch Analysis
- Upload multiple screenshots in one request
- Results shown per image with individual pattern counts
- Aggregate charts across all uploaded images
- Bar chart compares pattern counts across all files

### 8. 🔒 Input Validation
- File type validation via magic bytes (not just file extension)
- File size limits enforced
- URL format validation
- Pydantic schema validation on all API responses

### 9. 🐳 Docker Support
`docker-compose.yml` provided for containerized deployment.

---

## How to Run the Application

### Prerequisites

- **Python 3.10+** — [python.org](https://python.org)
- **Node.js 18+** — [nodejs.org](https://nodejs.org)
- **Git**

---

### Step 1: Clone / Open the Project

```powershell
cd "c:\Users\SUNIL\Desktop\dark patterns in UIUX"
```

---

### Step 2: Set Up the Backend

```powershell
# Navigate to backend
cd backend

# Create virtual environment
python -m venv .venv

# Activate virtual environment (Windows PowerShell)
.venv\Scripts\Activate.ps1

# Install all Python dependencies
pip install -r requirements.txt
```

---

### Step 3: Create the `.env` File

Create a file called `.env` inside the `backend/` folder:

```env
# Server
HOST=0.0.0.0
PORT=8000
DEBUG=true

# CORS — allow your frontend
ALLOWED_ORIGINS=http://localhost:3000

# Google Gemini Vision API (Optional but recommended for best accuracy)
# Get your key at: https://aistudio.google.com/app/apikey
GOOGLE_API_KEY=your_api_key_here

# Model configuration
YOLO_MODEL_PATH=yolov8n.pt
NLP_MODEL_NAME=facebook/bart-large-mnli

# Detection tuning
CONFIDENCE_THRESHOLD=0.25
OCR_GPU=false
OCR_LANGUAGES=en
```

> 💡 **Tip:** Even without `GOOGLE_API_KEY`, the application works using OCR + rule-based detection. Setting the key enables Gemini Vision for better accuracy.

---

### Step 4: Start the Backend Server

```powershell
# Make sure you're in backend/ with .venv activated
cd "c:\Users\SUNIL\Desktop\dark patterns in UIUX\backend"
.venv\Scripts\Activate.ps1

python -m app.main
```

**Expected output:**
```
INFO:     Loading AI models…
INFO:       [1/3] YOLOv8 vision model…
INFO:       ✅ Vision model OK
INFO:       [2/3] NLP / zero-shot model…
INFO:       ✅ NLP model OK
INFO:       [3/3] EasyOCR reader…
INFO:       ✅ OCR reader OK
INFO:     All models loaded ✅
INFO:     Uvicorn running on http://0.0.0.0:8000
```

> ⏳ First startup takes 30–60 seconds (EasyOCR downloads language models)

**Test the backend is running:**
```powershell
Invoke-RestMethod -Uri "http://localhost:8000/api/health"
# Should return: { status: "healthy", models_loaded: true }
```

---

### Step 5: Set Up the Frontend

Open a **new** PowerShell window:

```powershell
cd "c:\Users\SUNIL\Desktop\dark patterns in UIUX\frontend"

# Install Node.js dependencies
npm install

# Create frontend environment file
echo "NEXT_PUBLIC_API_URL=http://localhost:8000" > .env.local
```

---

### Step 6: Start the Frontend

```powershell
npm run dev
```

**Expected output:**
```
▲ Next.js 14.x
  - Local: http://localhost:3000
  - Ready in Xs
```

---

### Step 7: Open the Application

Open your browser and go to: **http://localhost:3000**

---

### Quick Start Summary

| Step | Command | Directory |
|------|---------|-----------|
| Activate venv | `.venv\Scripts\Activate.ps1` | `backend/` |
| Start backend | `python -m app.main` | `backend/` |
| Start frontend | `npm run dev` | `frontend/` |
| Open app | Browser → `http://localhost:3000` | — |

---

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `HOST` | `0.0.0.0` | Backend server host |
| `PORT` | `8000` | Backend server port |
| `DEBUG` | `true` | Enable auto-reload on code changes |
| `ALLOWED_ORIGINS` | `http://localhost:3000` | CORS allowed origins (comma-separated) |
| `GOOGLE_API_KEY` | *(empty)* | Google Gemini Vision API key (optional) |
| `YOLO_MODEL_PATH` | `yolov8n.pt` | Path to YOLO model weights file |
| `NLP_MODEL_NAME` | `facebook/bart-large-mnli` | HuggingFace model for zero-shot classification |
| `CONFIDENCE_THRESHOLD` | `0.25` | Minimum YOLO detection confidence (0.0–1.0) |
| `OCR_GPU` | `false` | Use GPU acceleration for EasyOCR |
| `OCR_LANGUAGES` | `en` | Comma-separated language codes for OCR |

---

## Troubleshooting

### Backend won't start — EasyOCR error
```
Solution: First run downloads EasyOCR models (~100MB). Wait and retry.
If it fails: pip install easyocr --upgrade
```

### "CORS error" in browser console
```
Solution: Make sure backend is running on port 8000.
Check ALLOWED_ORIGINS in .env includes http://localhost:3000
```

### No dark patterns detected on uploaded image
```
Causes:
  1. Image has no readable text (the OCR found nothing)
  2. Image text doesn't match any of the 100+ regex patterns
  3. The image is too low resolution for OCR to read

Solutions:
  - Use a proper UI screenshot with visible text
  - Try enabling GOOGLE_API_KEY for Gemini Vision
  - Check backend logs for OCR output
```

### Port 3000 already in use
```powershell
# Find and kill the process
netstat -ano | findstr :3000
taskkill /PID <PID> /F
```

### Port 8000 already in use
```powershell
netstat -ano | findstr :8000
taskkill /PID <PID> /F
```

### Frontend can't connect to backend
```
Check: Is backend running? → http://localhost:8000/api/health
Check: Is NEXT_PUBLIC_API_URL=http://localhost:8000 in frontend/.env.local?
```

---

## Acknowledgements

- **YOLOv8** by [Ultralytics](https://ultralytics.com)
- **EasyOCR** by [JaidedAI](https://github.com/JaidedAI/EasyOCR)
- **BART** zero-shot model by [Meta AI / HuggingFace](https://huggingface.co/facebook/bart-large-mnli)
- **Google Gemini Vision** by [Google DeepMind](https://deepmind.google/technologies/gemini/)
- **FastAPI** by [Sebastián Ramírez](https://fastapi.tiangolo.com)
- **Next.js** by [Vercel](https://nextjs.org)
- **Recharts** — charting library for React

---

*Dark Pattern Detection System — B.Tech Major Project*
*Powered by YOLOv8 · EasyOCR · HuggingFace · Google Gemini · FastAPI · Next.js*
