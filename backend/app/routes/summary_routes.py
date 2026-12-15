from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.database import get_db
from app.services.summary_service import SummaryService

router = APIRouter(prefix="/summary", tags=["Summary"])


class SummaryRequest(BaseModel):
    query: str = Field(
        default="Summarize the patient's major diagnoses, hospital course, treatments, and discharge information.",
        min_length=1
    )
    top_k: int = Field(default=10, ge=1, le=20)
    candidate_limit: int = Field(default=400, ge=50, le=1000)


@router.post("/patients/{subject_id}")
def summarize_patient(
    subject_id: int,
    request: SummaryRequest,
    db: Session = Depends(get_db)
):
    service = SummaryService(db)

    return service.generate_summary(
        subject_id=subject_id,
        hadm_id=None,
        query=request.query,
        top_k=request.top_k,
        candidate_limit=request.candidate_limit
    )


@router.post("/patients/{subject_id}/admissions/{hadm_id}")
def summarize_admission(
    subject_id: int,
    hadm_id: int,
    request: SummaryRequest,
    db: Session = Depends(get_db)
):
    service = SummaryService(db)

    return service.generate_summary(
        subject_id=subject_id,
        hadm_id=hadm_id,
        query=request.query,
        top_k=request.top_k,
        candidate_limit=request.candidate_limit
    )
