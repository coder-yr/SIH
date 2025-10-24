"""
API v1 router configuration
"""
from fastapi import APIRouter
from fastapi.responses import JSONResponse
from typing import Dict
from datetime import datetime
from app.core.config import settings

api_router = APIRouter()

# Include routers with lazy imports to avoid heavy import failures during tests
try:
    from app.api.v1.endpoints import auth as _auth
    api_router.include_router(_auth.router, prefix="/auth", tags=["authentication"])
except Exception as e:
    print(f"Error loading auth router: {str(e)}")
    raise  # Re-raise the exception to see what's wrong

try:
    from app.api.v1.endpoints import dpr_upload as _dpr_upload
    api_router.include_router(_dpr_upload.router, prefix="/dpr", tags=["dpr-upload"])
except Exception:
    # Optional in test environments without file/ai deps
    pass

try:
    from app.api.v1.endpoints import uploads_simple as _uploads_simple
    api_router.include_router(_uploads_simple.router, prefix="/dpr", tags=["dpr-upload"])
except Exception:
    pass

try:
    from app.api.v1.endpoints import dpr_analysis as _dpr_analysis
    api_router.include_router(_dpr_analysis.router, prefix="/analysis", tags=["dpr-analysis"])
except Exception:
    pass

try:
    from app.api.v1.endpoints import risk_prediction as _risk_prediction
    api_router.include_router(_risk_prediction.router, prefix="/risk", tags=["risk-prediction"])
except Exception:
    pass

try:
    from app.api.v1.endpoints import compliance as _compliance
    api_router.include_router(_compliance.router, prefix="/compliance", tags=["compliance"])
    print("✅ Successfully loaded compliance router")
except Exception as e:
    print(f"❌ Error loading compliance router: {str(e)}")
    # We raise the exception to see the error during startup
    raise

try:
    from app.api.v1.endpoints import reports as _reports
    api_router.include_router(_reports.router, prefix="/reports", tags=["reports"])
    print("✅ Successfully loaded reports router")
except Exception as e:
    print(f"❌ Error loading reports router: {str(e)}")
    # We raise the exception to see the error during startup
    raise

try:
    from app.api.v1.endpoints import users as _users
    api_router.include_router(_users.router, prefix="/users", tags=["users"])
except Exception:
    pass


@api_router.get("/health", tags=["health"])  # Enhanced health endpoint
async def health() -> JSONResponse:
    mongo_status = "unknown"
    nlp_status: Dict[str, str] = {"nlp": "unknown"}
    # Mongo
    try:
        from app.core.database import get_database
        db = await get_database()
        # ping
        await db.command("ping")
        mongo_status = "ok"
    except Exception:
        mongo_status = "down"
    # NLP
    try:
        from app.services.nlp_service import NLPService
        svc = NLPService()
        nlp_status = {
            "nlp": "ready" if getattr(svc, "nlp", None) else "fallback",
            "nltk": "ready" if getattr(svc, "nltk_ready", False) else "fallback",
        }
    except Exception:
        nlp_status = {"nlp": "error"}

    payload = {
        "status": "ok" if mongo_status == "ok" else "degraded",
        "version": settings.VERSION,
        "name": settings.PROJECT_NAME,
        "time": datetime.utcnow().isoformat() + "Z",
        "mongo": mongo_status,
        **nlp_status,
    }
    return JSONResponse(payload)