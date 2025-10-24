"""
FastAPI application configuration and setup
"""
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import JSONResponse
import logging

from app.core.config import settings
from app.api.v1 import api_router
from app.core.database import init_db
from app.db.mongodb import get_database, close_mongo_connection

# Configure logging
logging.basicConfig(level=logging.DEBUG)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan context manager for FastAPI app initialization and cleanup
    Replaces deprecated on_event handlers with modern lifespan API
    """
    try:
        # Initialize databases
        await init_db()
        print("🚀 DPR Assessment System started successfully!")
        
        yield  # Application runs here
    except Exception as e:
        print(f"❌ Application startup failed: {str(e)}")
        raise
    finally:
        try:
            # Cleanup
            await close_mongo_connection()
            print("👋 DPR Assessment System shutting down...")
        except Exception as e:
            print(f"⚠️ Error during shutdown: {str(e)}")


# Create FastAPI app instance with lifespan
app = FastAPI(
    title=settings.PROJECT_NAME,
    description="AI-Powered DPR Quality Assessment and Risk Prediction System",
    version="1.0.0",
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# CORS middleware - Allow all origins for development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins for development
    allow_credentials=False,  # Must be False when allow_origins is ["*"]
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["*"],
    max_age=3600,  # Cache preflight for 1 hour
)

# Trusted host middleware for security
# Disable TrustedHostMiddleware temporarily to fix CORS issues
# app.add_middleware(
#     TrustedHostMiddleware,
#     allowed_hosts=settings.ALLOWED_HOSTS
# )

# Add request logging middleware
@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Log request and response details for debugging"""
    print(f"🔍 Request: {request.method} {request.url.path}")
    if "/api/v1/analysis/" in request.url.path:
        print(f"🔍 Headers: {request.headers}")
    response = await call_next(request)
    print(f"🔍 Response status: {response.status_code}")
    return response

# Include API routes
app.include_router(api_router, prefix=settings.API_V1_STR)

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "DPR Quality Assessment System API",
        "version": "1.0.0",
        "status": "active",
        "docs_url": "/docs"
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "message": "System operational"}

@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    """Global HTTP exception handler"""
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail, "error": True}
    )