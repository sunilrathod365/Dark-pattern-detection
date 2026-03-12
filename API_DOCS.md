# Dark Pattern Detection API Documentation

## Base URL
```
http://localhost:8000
```

## Authentication
Currently no authentication required (add for production deployment).

---

## Endpoints

### 1. Health Check

Check API health and model loading status.

**Endpoint:** `GET /api/health`

**Response:**
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "models_loaded": true
}
```

---

### 2. Analyze Uploaded Image

Analyze an uploaded image for dark patterns.

**Endpoint:** `POST /api/analyze/upload`

**Content-Type:** `multipart/form-data`

**Parameters:**
- `file` (required): Image file (JPG, PNG, WEBP, max 10MB)

**Example Request:**
```bash
curl -X POST http://localhost:8000/api/analyze/upload \
  -F "file=@screenshot.png"
```

**Response:**
```json
{
  "success": true,
  "image_analyzed": "screenshot.png",
  "total_patterns": 2,
  "processing_time": 3.45,
  "annotated_image_path": "/results/annotated_screenshot.png",
  "detections": [
    {
      "dark_pattern": "scarcity",
      "confidence": 0.91,
      "ui_element": "Popup Banner",
      "description": "Artificial urgency created using limited-time messaging",
      "location": {
        "x": 100,
        "y": 200,
        "width": 400,
        "height": 150
      },
      "extracted_text": "Only 2 left in stock!",
      "severity": "high"
    }
  ]
}
```

---

### 3. Analyze URL

Analyze a website URL for dark patterns.

**Endpoint:** `POST /api/analyze/url`

**Content-Type:** `application/x-www-form-urlencoded`

**Parameters:**
- `url` (required): Website URL (must start with http:// or https://)

**Example Request:**
```bash
curl -X POST http://localhost:8000/api/analyze/url \
  -d "url=https://example.com"
```

**Response:** Same format as image upload endpoint

---

### 4. Get Pattern Types

Get information about supported dark pattern types.

**Endpoint:** `GET /api/patterns`

**Response:**
```json
{
  "patterns": {
    "confirmshaming": {
      "name": "Confirmshaming",
      "description": "Guilt-inducing language to manipulate user choice",
      "severity": "high",
      "examples": [
        "No, I don't like saving money",
        "I prefer paying full price"
      ]
    },
    "scarcity": {
      "name": "Scarcity",
      "description": "Artificial scarcity to create pressure",
      "severity": "medium",
      "examples": [
        "Only 2 left in stock!",
        "Limited quantity available"
      ]
    }
    // ... other patterns
  }
}
```

---

## Data Models

### DarkPatternDetection

```typescript
{
  dark_pattern: "confirmshaming" | "forced_action" | "misdirection" | 
                "scarcity" | "urgency" | "hidden_costs" | 
                "preselection" | "roach_motel" | "none",
  confidence: number,        // 0.0 to 1.0
  ui_element: string,        // e.g., "button", "popup", "banner"
  description: string,       // Human-readable explanation
  location: {
    x: number,
    y: number,
    width: number,
    height: number
  },
  extracted_text: string,    // Optional
  severity: "high" | "medium" | "low" | "none"
}
```

### AnalysisResponse

```typescript
{
  success: boolean,
  image_analyzed: string,
  total_patterns: number,
  processing_time: number,   // in seconds
  annotated_image_path: string,  // Optional
  detections: DarkPatternDetection[]
}
```

---

## Error Responses

### 400 Bad Request
```json
{
  "success": false,
  "error": "Invalid file format",
  "detail": "Only JPG, PNG, and WEBP formats are supported"
}
```

### 500 Internal Server Error
```json
{
  "success": false,
  "error": "Internal server error",
  "detail": "Failed to analyze image"
}
```

---

## Rate Limiting

Currently no rate limiting (implement for production).

Recommended: 10 requests per minute per IP.

---

## CORS

Allowed origins configured in `.env`:
```
ALLOWED_ORIGINS=http://localhost:3000,http://127.0.0.1:3000
```

---

## Performance

**Average Processing Times:**
- Image upload: 3-8 seconds (GPU) / 10-20 seconds (CPU)
- URL analysis: 5-15 seconds (includes scraping)

**Optimization Tips:**
- Use GPU for faster inference
- Implement caching for repeated analyses
- Use ONNX for model optimization

---

## Interactive Documentation

Visit these URLs when the server is running:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
