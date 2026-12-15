from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import text

from app.config import settings


class RagContextService:
    """
    Prepares patient/admission-specific evidence chunks for RAG.

    This service:
    1. fetches useful EHR events
    2. adds structured patient/admission metadata as evidence
    3. converts everything into clean text chunks
    """

    def __init__(self, db: Session):
        self.db = db
        self.schema = settings.LONGITUDINAL_SCHEMA
        self.events_readable = (
            f"{self.schema}.{settings.LONGITUDINAL_EVENTS_READABLE_VIEW}"
        )
        self.patient_index = (
            f"{self.schema}.{settings.PATIENT_INDEX_VIEW}"
        )

    @staticmethod
    def _rows_to_dicts(result):
        return [dict(row._mapping) for row in result]

    def get_patient_overview(self, subject_id: int) -> Optional[Dict[str, Any]]:
        query = text(f"""
            SELECT
                subject_id,
                gender,
                anchor_age,
                anchor_year,
                first_admit,
                last_discharge,
                n_admissions,
                n_icu_stays,
                n_ed_stays,
                n_total_events,
                n_labs,
                n_meds,
                n_notes,
                n_ed_events,
                n_icu_events
            FROM {self.patient_index}
            WHERE subject_id = :subject_id
        """)

        result = self.db.execute(
            query,
            {"subject_id": subject_id}
        ).first()

        return dict(result._mapping) if result else None

    def get_admission_overview(
        self,
        subject_id: int,
        hadm_id: int
    ) -> Optional[Dict[str, Any]]:
        query = text(f"""
            SELECT
                subject_id,
                hadm_id,
                COUNT(*) AS n_events,
                MIN(event_time) AS first_event,
                MAX(event_time) AS last_event,
                COUNT(*) FILTER (WHERE domain = 'NOTE') AS n_note_events,
                COUNT(*) FILTER (WHERE domain = 'HOSP' AND event_type = 'LAB') AS n_lab_events,
                COUNT(*) FILTER (WHERE domain = 'HOSP' AND event_type = 'MED') AS n_med_events
            FROM {self.events_readable}
            WHERE subject_id = :subject_id
              AND hadm_id = :hadm_id
            GROUP BY subject_id, hadm_id
        """)

        result = self.db.execute(
            query,
            {
                "subject_id": subject_id,
                "hadm_id": hadm_id
            }
        ).first()

        return dict(result._mapping) if result else None

    def build_structured_chunks(
        self,
        subject_id: int,
        hadm_id: Optional[int] = None
    ) -> List[Dict[str, Any]]:
        chunks = []

        patient = self.get_patient_overview(subject_id)

        if patient:
            text_value = (
                f"[STRUCTURED | PATIENT_OVERVIEW]\n"
                f"Subject {patient.get('subject_id')} has gender {patient.get('gender')} "
                f"and anchor age {patient.get('anchor_age')}. "
                f"The patient has {patient.get('n_admissions')} hospital admissions, "
                f"{patient.get('n_icu_stays')} ICU stays, "
                f"{patient.get('n_ed_stays')} ED stays, "
                f"{patient.get('n_total_events')} total longitudinal events, "
                f"{patient.get('n_notes')} note events, "
                f"{patient.get('n_labs')} lab events, and "
                f"{patient.get('n_meds')} medication events. "
                f"The first admission time is {patient.get('first_admit')} and "
                f"the last discharge time is {patient.get('last_discharge')}."
            )

            chunks.append({
                "chunk_id": f"subject_{subject_id}_structured_patient_overview",
                "text": text_value,
                "metadata": {
                    "event_id": None,
                    "subject_id": subject_id,
                    "hadm_id": None,
                    "stay_id": None,
                    "ed_stay_id": None,
                    "event_time": patient.get("first_admit"),
                    "event_end_time": patient.get("last_discharge"),
                    "domain": "STRUCTURED",
                    "event_type": "PATIENT_OVERVIEW",
                    "source_schema": self.schema,
                    "source_table": settings.PATIENT_INDEX_VIEW,
                    "source_id": str(subject_id),
                    "rag_priority": 0,
                }
            })

        if hadm_id is not None:
            admission = self.get_admission_overview(subject_id, hadm_id)

            if admission:
                text_value = (
                    f"[STRUCTURED | ADMISSION_OVERVIEW]\n"
                    f"Subject {subject_id} had hospital admission {hadm_id}. "
                    f"This admission contains {admission.get('n_events')} longitudinal events, "
                    f"{admission.get('n_note_events')} note events, "
                    f"{admission.get('n_lab_events')} lab events, and "
                    f"{admission.get('n_med_events')} medication events. "
                    f"The first event time for this admission is {admission.get('first_event')} "
                    f"and the last event time is {admission.get('last_event')}."
                )

                chunks.append({
                    "chunk_id": f"subject_{subject_id}_hadm_{hadm_id}_structured_admission_overview",
                    "text": text_value,
                    "metadata": {
                        "event_id": None,
                        "subject_id": subject_id,
                        "hadm_id": hadm_id,
                        "stay_id": None,
                        "ed_stay_id": None,
                        "event_time": admission.get("first_event"),
                        "event_end_time": admission.get("last_event"),
                        "domain": "STRUCTURED",
                        "event_type": "ADMISSION_OVERVIEW",
                        "source_schema": self.schema,
                        "source_table": self.events_readable,
                        "source_id": str(hadm_id),
                        "rag_priority": 0,
                    }
                })

        return chunks

    def fetch_candidate_events(
        self,
        subject_id: int,
        hadm_id: Optional[int] = None,
        limit: int = 500,
    ) -> List[Dict[str, Any]]:
        conditions = [
            "subject_id = :subject_id",
            "summary_readable IS NOT NULL",
            "summary_readable <> ''"
        ]

        params = {
            "subject_id": subject_id,
            "limit": limit,
        }

        if hadm_id is not None:
            conditions.append("hadm_id = :hadm_id")
            params["hadm_id"] = hadm_id

        where_clause = " AND ".join(conditions)

        query = text(f"""
            SELECT
                event_id,
                subject_id,
                hadm_id,
                stay_id,
                ed_stay_id,
                event_time,
                event_end_time,
                domain,
                event_type,
                summary_readable,
                source_schema,
                source_table,
                source_id,
                extra,
                CASE
                    WHEN domain = 'NOTE' AND event_type = 'DISCHARGE_NOTE' THEN 1
                    WHEN domain = 'NOTE' AND event_type = 'RADIOLOGY_REPORT' THEN 2
                    WHEN domain = 'HOSP' AND event_type = 'LAB'
                         AND summary_readable ILIKE '%abnormal%' THEN 3
                    WHEN domain = 'HOSP' AND event_type = 'MED' THEN 4
                    WHEN domain = 'HOSP' THEN 5
                    WHEN domain = 'ICU' THEN 6
                    WHEN domain = 'ED' THEN 7
                    ELSE 8
                END AS rag_priority
            FROM {self.events_readable}
            WHERE {where_clause}
            ORDER BY
                rag_priority ASC,
                event_time NULLS LAST
            LIMIT :limit
        """)

        result = self.db.execute(query, params)
        return self._rows_to_dicts(result)

    @staticmethod
    def build_chunk_text(event: Dict[str, Any]) -> str:
        event_time = event.get("event_time")
        event_time_str = str(event_time) if event_time else "unknown time"

        domain = event.get("domain") or "UNKNOWN_DOMAIN"
        event_type = event.get("event_type") or "UNKNOWN_EVENT"
        summary = event.get("summary_readable") or ""

        return (
            f"[{domain} | {event_type} | {event_time_str}]\n"
            f"{summary.strip()}"
        )

    @staticmethod
    def build_chunk_id(event: Dict[str, Any]) -> str:
        subject_id = event.get("subject_id")
        hadm_id = event.get("hadm_id") or "no_hadm"
        event_id = event.get("event_id") or event.get("source_id") or "no_event_id"

        return f"subject_{subject_id}_hadm_{hadm_id}_event_{event_id}"

    def build_rag_chunks(
        self,
        subject_id: int,
        hadm_id: Optional[int] = None,
        limit: int = 500,
    ) -> Dict[str, Any]:
        structured_chunks = self.build_structured_chunks(
            subject_id=subject_id,
            hadm_id=hadm_id
        )

        events = self.fetch_candidate_events(
            subject_id=subject_id,
            hadm_id=hadm_id,
            limit=limit
        )

        event_chunks = []

        for event in events:
            chunk_text = self.build_chunk_text(event)

            if not chunk_text.strip():
                continue

            event_chunks.append({
                "chunk_id": self.build_chunk_id(event),
                "text": chunk_text,
                "metadata": {
                    "event_id": event.get("event_id"),
                    "subject_id": event.get("subject_id"),
                    "hadm_id": event.get("hadm_id"),
                    "stay_id": event.get("stay_id"),
                    "ed_stay_id": event.get("ed_stay_id"),
                    "event_time": event.get("event_time"),
                    "event_end_time": event.get("event_end_time"),
                    "domain": event.get("domain"),
                    "event_type": event.get("event_type"),
                    "source_schema": event.get("source_schema"),
                    "source_table": event.get("source_table"),
                    "source_id": event.get("source_id"),
                    "rag_priority": event.get("rag_priority"),
                }
            })

        chunks = structured_chunks + event_chunks

        return {
            "subject_id": subject_id,
            "hadm_id": hadm_id,
            "structured_chunk_count": len(structured_chunks),
            "candidate_event_count": len(events),
            "chunk_count": len(chunks),
            "chunks": chunks
        }