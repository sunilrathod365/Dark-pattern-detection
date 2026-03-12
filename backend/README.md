# Dark Pattern Detection Backend

FastAPI backend for detecting dark patterns in UI/UX using Computer Vision (YOLOv8) and NLP (BERT).

## Setup

### Prerequisites
- Python 3.9+
- pip
- Virtual environment (recommended)

### Installation

1. Create and activate virtual environment:
```bash
python -m venv venv
# Windows
venv\Scripts\activate
# Linux/Mac
source venv/bin/activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Install Playwright browsers:
```bash
playwright install chromium
```

4. Create `.env` file:
```bash
copy .env.example .env
```

## Running the Server

### Development Mode
```bash
python -m app.main
```

Or using uvicorn directly:
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Production Mode
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

## API Endpoints

### Health Check
```
GET /api/health
```

### Analyze Uploaded Image
```
POST /api/analyze/upload
Content-Type: multipart/form-data
Body: file (image file)
```

### Analyze URL
```
POST /api/analyze/url
Content-Type: application/x-www-form-urlencoded
Body: url (website URL)
```

### Get Pattern Types
```
GET /api/patterns
```

## API Documentation

Once the server is running, visit:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Project Structure

```
backend/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI application
│   ├── config.py            # Configuration
│   ├── models/              # AI/ML models
│   │   ├── vision_model.py  # YOLOv8
│   │   ├── nlp_model.py     # BERT/RoBERTa
│   │   └── fusion.py        # Multi-modal fusion
│   ├── services/            # Business logic
│   │   ├── ocr.py          # Text extraction
│   │   ├── scraper.py      # Web scraping
│   │   ├── detector.py     # Pattern detection
│   │   └── analyzer.py     # Analysis orchestration
│   ├── api/                # API routes
│   │   └── routes.py
│   ├── schemas/            # Pydantic models
│   │   └── responses.py
│   └── utils/              # Utilities
│       ├── image_utils.py
│       └── text_utils.py
├── requirements.txt
└── README.md
```

## Model Information

### Vision Model (YOLOv8)
- Detects UI elements: buttons, popups, banners, modals, etc.
- Default: YOLOv8n (nano) for faster inference
- Custom model: Place fine-tuned weights in `models/` directory

### NLP Model (BERT)
- Analyzes text for dark pattern language
- Default: bert-base-uncased
- Uses zero-shot classification + rule-based patterns
- Custom model: Update `NLP_MODEL_NAME` in `.env`

### OCR (EasyOCR)
- Extracts text from UI elements
- Default language: English
- GPU acceleration optional

## Configuration

Edit `.env` file to configure:
- Model paths
- Confidence thresholds
- Server settings
- CORS origins
- OCR settings

## Notes

- First run will download model weights (~100MB for YOLOv8n, ~400MB for BERT)
- GPU recommended for faster inference (CPU fallback available)
- For production, fine-tune models on dark pattern datasets
