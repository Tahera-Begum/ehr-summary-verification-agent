from typing import Optional, Dict, Any, List

from sqlalchemy.orm import Session

from app.services.summary_service import SummaryService
from app.services.verification_service import VerificationService


class SummaryVerificationService:
    """
    Runs the full AI clinical review workflow:

    1. Retrieve patient/admission evidence using RAG.
    2. Generate evidence-grounded summary.
    3. Extract atomic claims from the summary.
    4. Verify each claim against retrieved EHR evidence.
    5. Return summary + evidence + verification results.

    Frontend-friendly behavior:
    - By default, full evidence text is hidden.
    - Evidence can be included with include_evidence=True.
    - Evidence text can be truncated for cleaner UI responses.
    """

    def __init__(self, db: Session):
        self.summary_service = SummaryService(db)
        self.verification_service = VerificationService(db)

    @staticmethod
    def _truncate_text(text: str, max_chars: int) -> str:
        if not text:
            return ""

        text = str(text).strip()

        if len(text) <= max_chars:
            return text

        return text[:max_chars] + "... [truncated]"

    def _compact_evidence_item(
        self,
        evidence_item: Dict[str, Any],
        evidence_text_max_chars: int
    ) -> Dict[str, Any]:
        """
        Keep only frontend-useful evidence fields and truncate text.
        """

        metadata = evidence_item.get("metadata", {}) or {}

        return {
            "rank": evidence_item.get("rank"),
            "score": evidence_item.get("score"),
            "chunk_id": evidence_item.get("chunk_id"),
            "text": self._truncate_text(
                evidence_item.get("text", ""),
                evidence_text_max_chars
            ),
            "metadata": {
                "event_id": metadata.get("event_id"),
                "subject_id": metadata.get("subject_id"),
                "hadm_id": metadata.get("hadm_id"),
                "event_time": metadata.get("event_time"),
                "domain": metadata.get("domain"),
                "event_type": metadata.get("event_type"),
                "source_schema": metadata.get("source_schema"),
                "source_table": metadata.get("source_table"),
                "source_id": metadata.get("source_id"),
                "rag_priority": metadata.get("rag_priority"),
            }
        }

    def _prepare_summary_evidence(
        self,
        evidence: List[Dict[str, Any]],
        include_evidence: bool,
        evidence_text_max_chars: int
    ) -> List[Dict[str, Any]]:
        if not include_evidence:
            return []

        return [
            self._compact_evidence_item(item, evidence_text_max_chars)
            for item in evidence
        ]

    def _prepare_verification_result(
        self,
        verification: Dict[str, Any],
        include_evidence: bool,
        evidence_text_max_chars: int
    ) -> Dict[str, Any]:
        """
        Removes or compacts retrieved evidence inside each claim result.
        """

        if not verification:
            return {}

        prepared = dict(verification)
        prepared_results = []

        for result in prepared.get("results", []):
            cleaned_result = {
                "claim": result.get("claim"),
                "status": result.get("status"),
                "evidence_ids": result.get("evidence_ids", []),
                "explanation": result.get("explanation"),
            }

            if include_evidence:
                retrieved_evidence = result.get("retrieved_evidence", [])
                cleaned_result["retrieved_evidence"] = [
                    self._compact_evidence_item(item, evidence_text_max_chars)
                    for item in retrieved_evidence
                ]

            prepared_results.append(cleaned_result)

        prepared["results"] = prepared_results
        return prepared

    def summarize_and_verify(
        self,
        subject_id: int,
        query: str,
        hadm_id: Optional[int] = None,
        summary_top_k: int = 10,
        summary_candidate_limit: int = 400,
        verification_top_k: int = 5,
        verification_candidate_limit: int = 400,
        include_evidence: bool = False,
        evidence_text_max_chars: int = 800,
    ) -> Dict[str, Any]:

        summary_result = self.summary_service.generate_summary(
            subject_id=subject_id,
            hadm_id=hadm_id,
            query=query,
            top_k=summary_top_k,
            candidate_limit=summary_candidate_limit
        )

        summary_text = summary_result.get("summary", "")
        raw_summary_evidence = summary_result.get("evidence", [])

        verification_result = self.verification_service.verify_summary(
            subject_id=subject_id,
            hadm_id=hadm_id,
            summary=summary_text,
            top_k=verification_top_k,
            candidate_limit=verification_candidate_limit
        )

        raw_verification = verification_result.get("verification", {})

        prepared_summary_evidence = self._prepare_summary_evidence(
            evidence=raw_summary_evidence,
            include_evidence=include_evidence,
            evidence_text_max_chars=evidence_text_max_chars
        )

        prepared_verification = self._prepare_verification_result(
            verification=raw_verification,
            include_evidence=include_evidence,
            evidence_text_max_chars=evidence_text_max_chars
        )

        return {
            "subject_id": subject_id,
            "hadm_id": hadm_id,
            "query": query,

            "summary": summary_text,

            "claims": verification_result.get("claims", []),
            "extracted_claim_count": verification_result.get(
                "extracted_claim_count",
                0
            ),

            "verification": prepared_verification,

            "summary_retrieved_count": summary_result.get("retrieved_count", 0),
            "summary_evidence_count": len(raw_summary_evidence),
            "summary_evidence": prepared_summary_evidence,

            "include_evidence": include_evidence,
            "evidence_text_max_chars": evidence_text_max_chars
        }