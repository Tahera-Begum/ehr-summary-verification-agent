import json
import re
from typing import Optional, Dict, Any, List

from sqlalchemy.orm import Session

from app.services.llm_service import LLMService
from app.services.vector_search_service import VectorSearchService
from app.services.claim_extraction_service import ClaimExtractionService


class VerificationService:
    """
    Verifies clinical claims against retrieved EHR evidence.

    Workflow:
    1. Take a claim.
    2. Retrieve relevant EHR chunks using vector search.
    3. Ask LLM whether the claim is supported by the evidence.
    4. Return structured verification result.
    """

    VALID_STATUSES = {
        "supported",
        "partially_supported",
        "unsupported",
        "contradicted"
    }

    def __init__(self, db: Session):
        self.db = db
        self.llm_service = LLMService()
        self.vector_search_service = VectorSearchService(db)
        self.claim_extraction_service = ClaimExtractionService()

    @staticmethod
    def _extract_json_from_response(response: str) -> Dict[str, Any]:
        if not response or not response.strip():
            return {}

        cleaned = response.strip()
        cleaned = cleaned.replace("```json", "").replace("```", "").strip()

        try:
            return json.loads(cleaned)
        except json.JSONDecodeError:
            pass

        match = re.search(r"\{.*\}", cleaned, re.DOTALL)
        if match:
            try:
                return json.loads(match.group(0))
            except json.JSONDecodeError:
                pass

        return {}

    @staticmethod
    def _truncate_text(text: str, max_chars: int = 1800) -> str:
        if not text:
            return ""

        text = text.strip()

        if len(text) <= max_chars:
            return text

        return text[:max_chars] + "... [truncated]"

    def build_verification_prompt(
        self,
        claim: str,
        evidence_results: List[Dict[str, Any]]
    ) -> str:
        evidence_blocks = []

        for item in evidence_results:
            metadata = item.get("metadata", {})
            evidence_blocks.append(
                f"Evidence ID: {item.get('chunk_id')}\n"
                f"Rank: {item.get('rank')}\n"
                f"Similarity Score: {item.get('score')}\n"
                f"Domain: {metadata.get('domain')}\n"
                f"Event Type: {metadata.get('event_type')}\n"
                f"Event Time: {metadata.get('event_time')}\n"
                f"Source Table: {metadata.get('source_table')}\n"
                f"Text:\n{self._truncate_text(item.get('text', ''))}\n"
            )

        evidence_text = "\n---\n".join(evidence_blocks)

        return f"""
You are a strict clinical evidence verification assistant.

Your task is to determine whether the clinical claim is supported by the retrieved EHR evidence.

Use ONLY the evidence provided below.

Allowed status labels:
- supported: the evidence clearly and directly supports the claim.
- partially_supported: some evidence supports the claim, but important details are missing or uncertain.
- unsupported: the evidence does not support the claim.
- contradicted: the evidence conflicts with the claim.

Strict clinical interpretation rules:
1. Do not use outside medical knowledge.
2. Do not assume facts not present in the evidence.
3. A medication name merely appearing in text does NOT mean it was administered.
4. A medication listed under "Allergies" means it is an allergy/intolerance entry, NOT an administered medication.
5. A medication listed under "Past Medical History", "Home Medications", or "Medication History" does NOT prove it was administered during the admission.
6. For claims like "X was administered", "X was given", or "the patient received X", the evidence must explicitly show administration, order, treatment, medication event, or active medication use.
7. Radiology reports, allergy sections, problem lists, and history sections should not be used as direct proof of medication administration unless they explicitly state the drug was given/administered.
8. If the only evidence is an allergy list containing the medication, the claim that the medication was administered should be marked "unsupported" or "contradicted", not "supported".
9. If evidence is weak or incomplete, prefer "unsupported" over "supported".
10. Return ONLY valid JSON.

The JSON must follow this exact structure:

{{
  "claim": "...",
  "status": "supported | partially_supported | unsupported | contradicted",
  "evidence_ids": ["..."],
  "explanation": "Brief explanation of why this status was chosen."
}}

Clinical claim:
{claim}

Retrieved EHR evidence:
{evidence_text}
""".strip()

    def verify_claim(
        self,
        subject_id: int,
        claim: str,
        hadm_id: Optional[int] = None,
        top_k: int = 5,
        candidate_limit: int = 400
    ) -> Dict[str, Any]:
        if not claim or not claim.strip():
            return {
                "claim": claim,
                "status": "unsupported",
                "evidence_ids": [],
                "explanation": "Empty claim cannot be verified.",
                "retrieved_evidence": []
            }

        search_result = self.vector_search_service.search_patient_context(
            subject_id=subject_id,
            hadm_id=hadm_id,
            query=claim,
            top_k=top_k,
            candidate_limit=candidate_limit
        )

        evidence_results = search_result.get("results", [])

        if not evidence_results:
            return {
                "claim": claim,
                "status": "unsupported",
                "evidence_ids": [],
                "explanation": "No relevant evidence was retrieved for this claim.",
                "retrieved_evidence": []
            }

        prompt = self.build_verification_prompt(
            claim=claim,
            evidence_results=evidence_results
        )

        response = self.llm_service.generate(prompt)
        parsed = self._extract_json_from_response(response)

        status = str(parsed.get("status", "unsupported")).strip().lower()

        if status not in self.VALID_STATUSES:
            status = "unsupported"

        evidence_ids = parsed.get("evidence_ids", [])

        if not isinstance(evidence_ids, list):
            evidence_ids = []

        explanation = parsed.get("explanation", "")

        if not explanation:
            explanation = "The verifier did not provide a clear explanation."

        return {
            "claim": claim.strip(),
            "status": status,
            "evidence_ids": evidence_ids,
            "explanation": explanation,
            "retrieved_evidence": evidence_results
        }

    def verify_claims(
        self,
        subject_id: int,
        claims: List[str],
        hadm_id: Optional[int] = None,
        top_k: int = 5,
        candidate_limit: int = 400
    ) -> Dict[str, Any]:
        results = []

        for claim in claims:
            if not isinstance(claim, str) or not claim.strip():
                continue

            result = self.verify_claim(
                subject_id=subject_id,
                hadm_id=hadm_id,
                claim=claim,
                top_k=top_k,
                candidate_limit=candidate_limit
            )

            results.append(result)

        status_counts = {}

        for result in results:
            status = result.get("status", "unsupported")
            status_counts[status] = status_counts.get(status, 0) + 1

        return {
            "subject_id": subject_id,
            "hadm_id": hadm_id,
            "claim_count": len(results),
            "status_counts": status_counts,
            "results": results
        }

    def verify_summary(
        self,
        subject_id: int,
        summary: str,
        hadm_id: Optional[int] = None,
        top_k: int = 5,
        candidate_limit: int = 400
    ) -> Dict[str, Any]:
        extraction_result = self.claim_extraction_service.extract_claims(summary)
        claims = extraction_result.get("claims", [])

        verification_result = self.verify_claims(
            subject_id=subject_id,
            hadm_id=hadm_id,
            claims=claims,
            top_k=top_k,
            candidate_limit=candidate_limit
        )

        return {
            "subject_id": subject_id,
            "hadm_id": hadm_id,
            "summary": summary,
            "extracted_claim_count": len(claims),
            "claims": claims,
            "verification": verification_result
        }