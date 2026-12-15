from typing import List, Optional

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.database import get_db
from app.services.claim_extraction_service import ClaimExtractionService
from app.services.verification_service import VerificationService

router = APIRouter(prefix="/verify", tags=["Verification"])


class ClaimExtractionRequest(BaseModel):
    summary: str = Field(..., min_length=1)


class VerifyClaimRequest(BaseModel):
    claim: str = Field(..., min_length=1)
    top_k: int = Field(default=5, ge=1, le=10)
    candidate_limit: int = Field(default=400, ge=50, le=1000)


class VerifyClaimsRequest(BaseModel):
    claims: List[str] = Field(..., min_length=1)
    top_k: int = Field(default=5, ge=1, le=10)
    candidate_limit: int = Field(default=400, ge=50, le=1000)


class VerifySummaryRequest(BaseModel):
    summary: str = Field(..., min_length=1)
    top_k: int = Field(default=5, ge=1, le=10)
    candidate_limit: int = Field(default=400, ge=50, le=1000)


@router.post("/extract-claims")
def extract_claims(request: ClaimExtractionRequest):
    service = ClaimExtractionService()

    return service.extract_claims(
        summary=request.summary
    )


@router.post("/patients/{subject_id}/claim")
def verify_patient_claim(
    subject_id: int,
    request: VerifyClaimRequest,
    hadm_id: Optional[int] = None,
    db: Session = Depends(get_db)
):
    service = VerificationService(db)

    return service.verify_claim(
        subject_id=subject_id,
        hadm_id=hadm_id,
        claim=request.claim,
        top_k=request.top_k,
        candidate_limit=request.candidate_limit
    )


@router.post("/patients/{subject_id}/claims")
def verify_patient_claims(
    subject_id: int,
    request: VerifyClaimsRequest,
    hadm_id: Optional[int] = None,
    db: Session = Depends(get_db)
):
    service = VerificationService(db)

    return service.verify_claims(
        subject_id=subject_id,
        hadm_id=hadm_id,
        claims=request.claims,
        top_k=request.top_k,
        candidate_limit=request.candidate_limit
    )


@router.post("/patients/{subject_id}/summary")
def verify_patient_summary(
    subject_id: int,
    request: VerifySummaryRequest,
    hadm_id: Optional[int] = None,
    db: Session = Depends(get_db)
):
    service = VerificationService(db)

    return service.verify_summary(
        subject_id=subject_id,
        hadm_id=hadm_id,
        summary=request.summary,
        top_k=request.top_k,
        candidate_limit=request.candidate_limit
    )


@router.post("/patients/{subject_id}/admissions/{hadm_id}/claim")
def verify_admission_claim(
    subject_id: int,
    hadm_id: int,
    request: VerifyClaimRequest,
    db: Session = Depends(get_db)
):
    service = VerificationService(db)

    return service.verify_claim(
        subject_id=subject_id,
        hadm_id=hadm_id,
        claim=request.claim,
        top_k=request.top_k,
        candidate_limit=request.candidate_limit
    )


@router.post("/patients/{subject_id}/admissions/{hadm_id}/claims")
def verify_admission_claims(
    subject_id: int,
    hadm_id: int,
    request: VerifyClaimsRequest,
    db: Session = Depends(get_db)
):
    service = VerificationService(db)

    return service.verify_claims(
        subject_id=subject_id,
        hadm_id=hadm_id,
        claims=request.claims,
        top_k=request.top_k,
        candidate_limit=request.candidate_limit
    )


@router.post("/patients/{subject_id}/admissions/{hadm_id}/summary")
def verify_admission_summary(
    subject_id: int,
    hadm_id: int,
    request: VerifySummaryRequest,
    db: Session = Depends(get_db)
):
    service = VerificationService(db)

    return service.verify_summary(
        subject_id=subject_id,
        hadm_id=hadm_id,
        summary=request.summary,
        top_k=request.top_k,
        candidate_limit=request.candidate_limit
    )