from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.services.longitudinal_service import LongitudinalService

router = APIRouter(prefix="/patients", tags=["Patients"])


@router.get("")
def get_patients(
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    min_notes: Optional[int] = Query(default=None, ge=0),
    max_events: Optional[int] = Query(default=None, ge=0),
    db: Session = Depends(get_db)
):
    service = LongitudinalService(db)

    patients = service.get_patients(
        limit=limit,
        offset=offset,
        min_notes=min_notes,
        max_events=max_events
    )

    return {
        "limit": limit,
        "offset": offset,
        "count": len(patients),
        "patients": patients
    }


@router.get("/{subject_id}")
def get_patient_overview(
    subject_id: int,
    db: Session = Depends(get_db)
):
    service = LongitudinalService(db)
    patient = service.get_patient_overview(subject_id)

    if not patient:
        raise HTTPException(
            status_code=404,
            detail="Patient not found"
        )

    return patient


@router.get("/{subject_id}/record")
def get_patient_record(
    subject_id: int,
    db: Session = Depends(get_db)
):
    service = LongitudinalService(db)
    record = service.get_patient_record(subject_id)

    if not record:
        raise HTTPException(
            status_code=404,
            detail="Patient record not found"
        )

    return record


@router.get("/{subject_id}/timeline")
def get_patient_timeline(
    subject_id: int,
    hadm_id: Optional[int] = None,
    domain: Optional[str] = None,
    event_type: Optional[str] = None,
    limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db)
):
    service = LongitudinalService(db)

    timeline = service.get_patient_timeline(
        subject_id=subject_id,
        hadm_id=hadm_id,
        domain=domain,
        event_type=event_type,
        limit=limit,
        offset=offset
    )

    return {
        "subject_id": subject_id,
        "hadm_id": hadm_id,
        "limit": limit,
        "offset": offset,
        "count": len(timeline),
        "timeline": timeline
    }


@router.get("/{subject_id}/events")
def get_patient_events(
    subject_id: int,
    hadm_id: Optional[int] = None,
    domain: Optional[str] = None,
    event_type: Optional[str] = None,
    limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db)
):
    service = LongitudinalService(db)

    events = service.get_patient_events(
        subject_id=subject_id,
        hadm_id=hadm_id,
        domain=domain,
        event_type=event_type,
        limit=limit,
        offset=offset
    )

    return {
        "subject_id": subject_id,
        "hadm_id": hadm_id,
        "domain": domain,
        "event_type": event_type,
        "limit": limit,
        "offset": offset,
        "count": len(events),
        "events": events
    }


@router.get("/{subject_id}/admissions")
def get_patient_admissions(
    subject_id: int,
    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db)
):
    service = LongitudinalService(db)
    admissions = service.get_patient_admissions(subject_id, limit)

    return {
        "subject_id": subject_id,
        "count": len(admissions),
        "admissions": admissions
    }


@router.get("/{subject_id}/admissions/{hadm_id}/events")
def get_admission_events(
    subject_id: int,
    hadm_id: int,
    domain: Optional[str] = None,
    event_type: Optional[str] = None,
    limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db)
):
    service = LongitudinalService(db)

    events = service.get_patient_events(
        subject_id=subject_id,
        hadm_id=hadm_id,
        domain=domain,
        event_type=event_type,
        limit=limit,
        offset=offset
    )

    return {
        "subject_id": subject_id,
        "hadm_id": hadm_id,
        "domain": domain,
        "event_type": event_type,
        "limit": limit,
        "offset": offset,
        "count": len(events),
        "events": events
    }


@router.get("/{subject_id}/event-counts")
def get_patient_event_type_counts(
    subject_id: int,
    db: Session = Depends(get_db)
):
    service = LongitudinalService(db)
    counts = service.get_event_type_counts(subject_id)

    return {
        "subject_id": subject_id,
        "counts": counts
    }