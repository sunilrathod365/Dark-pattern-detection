"""FastAPI main application."""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import logging
import sys

from .config import settings

# Configure logging FIRST
logging.basicConfig(
    level=logging.DEBUG if settings.DEBUG else logging.WARNING,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan — load models on startup, cleanup on shutdown."""
    from .api.routes import get_analyzer, analyzer as _analyzer_ref
    
    logger.info("=" * 60)
    logger.info("STARTING Dark Pattern Detection API")
    logger.info("=" * 60)
    
    try:
        # Pre-load all AI models at startup
        analyzer_instance = get_analyzer()
        logger.info("✅ All models loaded successfully at startup")
    except Exception as e:
        logger.error(f"❌ Error loading models at startup: {e}")
        logger.warning("Server will start without models — they will load on first request")
    
    yield  # Application is running
    
    # Cleanup on shutdown
    logger.info("Shutting down — unloading models...")
    from .api.routes import analyzer
    if analyzer:
        try:
            analyzer.unload_models()
        except Exception as e:
            logger.error(f"Error unloading models: {e}")
    logger.info("Shutdown complete")


# Create FastAPI app with lifespan
app = FastAPI(
    title="Dark Pattern Detection API",
    description="AI-powered dark pattern detection using Computer Vision and NLP",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# Configure CORS — be permissive in development
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
from .api.routes import router
app.include_router(router)


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "Dark Pattern Detection API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/api/health"
    }


@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler."""
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "error": "Internal server error",
            "detail": str(exc) if settings.DEBUG else "An error occurred"
        }
    )


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "app.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
        log_level="debug" if settings.DEBUG else "warning"
    )
