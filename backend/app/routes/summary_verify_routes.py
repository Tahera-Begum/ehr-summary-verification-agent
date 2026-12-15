from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.database import get_db
from app.services.summary_verification_service import SummaryVerificationService

router = APIRouter(prefix="/summary-verify", tags=["Summary + Verification"])


class SummaryVerificationRequest(BaseModel):
    query: str = Field(
        default="Summarize the patient's major diagnoses, hospital course, treatments, and discharge information, then verify the summary against the retrieved EHR evidence.",
        min_length=1
    )

    summary_top_k: int = Field(default=10, ge=1, le=20)
    summary_candidate_limit: int = Field(default=400, ge=50, le=1000)

    verification_top_k: int = Field(default=5, ge=1, le=10)
    verification_candidate_limit: int = Field(default=400, ge=50, le=1000)

    include_evidence: bool = Field(default=False)
    evidence_text_max_chars: int = Field(default=800, ge=100, le=30000)


@router.post("/patients/{subject_id}")
def summarize_and_verify_patient(
    subject_id: int,
    request: SummaryVerificationRequest,
    db: Session = Depends(get_db)
):
    service = SummaryVerificationService(db)

    return service.summarize_and_verify(
        subject_id=subject_id,
        hadm_id=None,
        query=request.query,
        summary_top_k=request.summary_top_k,
        summary_candidate_limit=request.summary_candidate_limit,
        verification_top_k=request.verification_top_k,
        verification_candidate_limit=request.verification_candidate_limit,
        include_evidence=request.include_evidence,
        evidence_text_max_chars=request.evidence_text_max_chars
    )


@router.post("/patients/{subject_id}/admissions/{hadm_id}")
def summarize_and_verify_admission(
    subject_id: int,
    hadm_id: int,
    request: SummaryVerificationRequest,
    db: Session = Depends(get_db)
):
    service = SummaryVerificationService(db)

    return service.summarize_and_verify(
        subject_id=subject_id,
        hadm_id=hadm_id,
        query=request.query,
        summary_top_k=request.summary_top_k,
        summary_candidate_limit=request.summary_candidate_limit,
        verification_top_k=request.verification_top_k,
        verification_candidate_limit=request.verification_candidate_limit,
        include_evidence=request.include_evidence,
        evidence_text_max_chars=request.evidence_text_max_chars
    )