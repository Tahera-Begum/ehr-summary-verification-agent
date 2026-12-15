from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.services.rag_context_service import RagContextService

from pydantic import BaseModel, Field
from app.services.vector_search_service import VectorSearchService

router = APIRouter(prefix="/rag", tags=["RAG"])

class RagSearchRequest(BaseModel):
    query: str = Field(..., min_length=1)
    top_k: int = Field(default=8, ge=1, le=20)
    candidate_limit: int = Field(default=300, ge=20, le=1000)

@router.get("/patients/{subject_id}/preview")
def preview_patient_rag_context(
    subject_id: int,
    limit: int = Query(default=200, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    service = RagContextService(db)

    result = service.build_rag_chunks(
        subject_id=subject_id,
        hadm_id=None,
        limit=limit
    )

    return result


@router.get("/patients/{subject_id}/admissions/{hadm_id}/preview")
def preview_admission_rag_context(
    subject_id: int,
    hadm_id: int,
    limit: int = Query(default=200, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    service = RagContextService(db)

    result = service.build_rag_chunks(
        subject_id=subject_id,
        hadm_id=hadm_id,
        limit=limit
    )

@router.post("/patients/{subject_id}/search")
def search_patient_rag_context(
    subject_id: int,
    request: RagSearchRequest,
    db: Session = Depends(get_db)
):
    service = VectorSearchService(db)

    return service.search_patient_context(
        subject_id=subject_id,
        hadm_id=None,
        query=request.query,
        top_k=request.top_k,
        candidate_limit=request.candidate_limit
    )


@router.post("/patients/{subject_id}/admissions/{hadm_id}/search")
def search_admission_rag_context(
    subject_id: int,
    hadm_id: int,
    request: RagSearchRequest,
    db: Session = Depends(get_db)
):
    service = VectorSearchService(db)

    return service.search_patient_context(
        subject_id=subject_id,
        hadm_id=hadm_id,
        query=request.query,
        top_k=request.top_k,
        candidate_limit=request.candidate_limit
    )

    return result