from typing import Optional
from sqlalchemy.orm import Session
from sqlalchemy import text
from app.config import settings


class LongitudinalService:
    def __init__(self, db: Session):
        self.db = db
        self.schema = settings.LONGITUDINAL_SCHEMA

        self.patient_index = (
            f"{self.schema}.{settings.PATIENT_INDEX_VIEW}"
        )
        self.patient_record = (
            f"{self.schema}.{settings.PATIENT_RECORD_VIEW}"
        )
        self.patient_timeline = (
            f"{self.schema}.{settings.PATIENT_TIMELINE_VIEW}"
        )
        self.events_readable = (
            f"{self.schema}.{settings.LONGITUDINAL_EVENTS_READABLE_VIEW}"
        )

    @staticmethod
    def _rows_to_dicts(result):
        return [dict(row._mapping) for row in result]

    def get_patients(
        self,
        limit: int = 20,
        offset: int = 0,
        min_notes: Optional[int] = None,
        max_events: Optional[int] = None,
    ):
        conditions = []
        params = {
            "limit": limit,
            "offset": offset,
        }

        if min_notes is not None:
            conditions.append("n_notes >= :min_notes")
            params["min_notes"] = min_notes

        if max_events is not None:
            conditions.append("n_total_events <= :max_events")
            params["max_events"] = max_events

        where_clause = ""
        if conditions:
            where_clause = "WHERE " + " AND ".join(conditions)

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
            {where_clause}
            ORDER BY n_notes DESC, n_total_events DESC
            LIMIT :limit OFFSET :offset
        """)

        result = self.db.execute(query, params)
        return self._rows_to_dicts(result)

    def get_patient_overview(self, subject_id: int):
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

    def get_patient_record(self, subject_id: int):
        query = text(f"""
            SELECT
                subject_id,
                patient_summary,
                encounters,
                timeline
            FROM {self.patient_record}
            WHERE subject_id = :subject_id
        """)

        result = self.db.execute(
            query,
            {"subject_id": subject_id}
        ).first()

        return dict(result._mapping) if result else None

    def get_patient_timeline(
        self,
        subject_id: int,
        hadm_id: Optional[int] = None,
        domain: Optional[str] = None,
        event_type: Optional[str] = None,
        limit: int = 100,
        offset: int = 0,
    ):
        conditions = ["subject_id = :subject_id"]
        params = {
            "subject_id": subject_id,
            "limit": limit,
            "offset": offset,
        }

        if hadm_id is not None:
            conditions.append("hadm_id = :hadm_id")
            params["hadm_id"] = hadm_id

        if domain:
            conditions.append("domain = :domain")
            params["domain"] = domain

        if event_type:
            conditions.append("event_type = :event_type")
            params["event_type"] = event_type

        where_clause = " AND ".join(conditions)

        query = text(f"""
            SELECT
                subject_id,
                hadm_id,
                stay_id,
                ed_stay_id,
                event_time,
                event_end_time,
                domain,
                event_type,
                summary,
                source_schema,
                source_table,
                source_id,
                extra
            FROM {self.patient_timeline}
            WHERE {where_clause}
            ORDER BY event_time NULLS LAST
            LIMIT :limit OFFSET :offset
        """)

        result = self.db.execute(query, params)
        return self._rows_to_dicts(result)

    def get_patient_events(
        self,
        subject_id: int,
        hadm_id: Optional[int] = None,
        domain: Optional[str] = None,
        event_type: Optional[str] = None,
        limit: int = 100,
        offset: int = 0,
    ):
        conditions = ["subject_id = :subject_id"]
        params = {
            "subject_id": subject_id,
            "limit": limit,
            "offset": offset,
        }

        if hadm_id is not None:
            conditions.append("hadm_id = :hadm_id")
            params["hadm_id"] = hadm_id

        if domain:
            conditions.append("domain = :domain")
            params["domain"] = domain

        if event_type:
            conditions.append("event_type = :event_type")
            params["event_type"] = event_type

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
                extra
            FROM {self.events_readable}
            WHERE {where_clause}
            ORDER BY event_time NULLS LAST
            LIMIT :limit OFFSET :offset
        """)

        result = self.db.execute(query, params)
        return self._rows_to_dicts(result)

    def get_patient_admissions(self, subject_id: int, limit: int = 20):
        query = text(f"""
            SELECT
                subject_id,
                hadm_id,
                COUNT(*) AS n_events,
                MIN(event_time) AS first_event,
                MAX(event_time) AS last_event
            FROM {self.events_readable}
            WHERE subject_id = :subject_id
              AND hadm_id IS NOT NULL
            GROUP BY subject_id, hadm_id
            ORDER BY n_events DESC
            LIMIT :limit
        """)

        result = self.db.execute(
            query,
            {
                "subject_id": subject_id,
                "limit": limit
            }
        )

        return self._rows_to_dicts(result)

    def get_event_type_counts(self, subject_id: int):
        query = text(f"""
            SELECT
                domain,
                event_type,
                COUNT(*) AS count
            FROM {self.events_readable}
            WHERE subject_id = :subject_id
            GROUP BY domain, event_type
            ORDER BY count DESC
        """)

        result = self.db.execute(
            query,
            {"subject_id": subject_id}
        )

        return self._rows_to_dicts(result)