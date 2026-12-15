from fastapi import APIRouter, HTTPException

from app.database import test_connection

from app.services.embedding_service import EmbeddingService
from app.services.llm_service import LLMService

router = APIRouter(prefix="/health", tags=["Health"])


@router.get("")
def health_check():
    return {
        "status": "ok",
        "message": "EHR AI Agent backend is running"
    }


@router.get("/db")
def db_health_check():
    try:
        connected = test_connection()
        return {
            "status": "ok" if connected else "error",
            "database_connected": connected
        }
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Database connection failed: {str(exc)}"
        )

@router.get("/embedding")
def embedding_health_check():
    try:
        service = EmbeddingService()
        return service.health_check()
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Embedding health check failed: {str(exc)}"
        )
@router.get("/llm")
def llm_health_check():
    try:
        service = LLMService()
        return {
            "status": "ok",
            "llm": service.health_check()
        }
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"LLM health check failed: {str(exc)}"
        )