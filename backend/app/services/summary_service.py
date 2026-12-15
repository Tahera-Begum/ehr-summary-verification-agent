from typing import Optional, Dict, Any, List

from sqlalchemy.orm import Session

from app.services.vector_search_service import VectorSearchService
from app.services.llm_service import LLMService


class SummaryService:
    """
    Creates evidence-grounded patient/admission summaries.

    Workflow:
    1. Use vector search to retrieve relevant EHR evidence.
    2. Build a safe grounded summarization prompt.
    3. Call the LLM.
    4. Return summary + evidence.
    """

    def __init__(self, db: Session):
        self.vector_search_service = VectorSearchService(db)
        self.llm_service = LLMService()

    def build_summary_prompt(
        self,
        query: str,
        evidence_results: List[Dict[str, Any]]
    ) -> str:
        evidence_blocks = []

        for item in evidence_results:
            metadata = item.get("metadata", {})
            evidence_blocks.append(
                f"Evidence ID: {item.get('chunk_id')}\n"
                f"Rank: {item.get('rank')}\n"
                f"Domain: {metadata.get('domain')}\n"
                f"Event Type: {metadata.get('event_type')}\n"
                f"Event Time: {metadata.get('event_time')}\n"
                f"Source Table: {metadata.get('source_table')}\n"
                f"Text:\n{item.get('text')}\n"
            )

        evidence_text = "\n---\n".join(evidence_blocks)

        prompt = f"""
You are an AI clinical summarization assistant working with de-identified MIMIC-IV EHR data.

Your task is to answer the user's clinical question using ONLY the retrieved evidence below.

Important rules:
1. Answer the user's question directly first.
2. Do not force a full hospital-course summary if the user asked a specific question.
3. Do not invent clinical facts.
4. If something is not supported by the evidence, say "Not found in retrieved evidence."
5. Mention uncertainty when evidence is incomplete.
6. Include Evidence IDs beside important claims.
7. Do not provide medical advice. Only summarize or answer based on the record.

User question:
{query}

Retrieved EHR evidence:
{evidence_text}

Generate the response using this format:

## Direct Answer
- Directly answer the user's question in 1-3 sentences.

## Supporting Evidence
- List the evidence that supports the answer, with Evidence IDs.

## Relevant Clinical Context
- Add only relevant background from the evidence.
- If the user asked a narrow question, keep this section short.

## Missing or Unclear Information
- State what cannot be determined from the retrieved evidence.

## Evidence Used
- List the most important Evidence IDs used.
"""
        return prompt.strip()

    def generate_summary(
        self,
        subject_id: int,
        query: str,
        hadm_id: Optional[int] = None,
        top_k: int = 10,
        candidate_limit: int = 400,
    ) -> Dict[str, Any]:

        search_result = self.vector_search_service.search_patient_context(
            subject_id=subject_id,
            hadm_id=hadm_id,
            query=query,
            top_k=top_k,
            candidate_limit=candidate_limit
        )

        evidence_results = search_result.get("results", [])

        if not evidence_results:
            return {
                "subject_id": subject_id,
                "hadm_id": hadm_id,
                "query": query,
                "summary": "No relevant evidence found for this patient/admission.",
                "retrieved_count": 0,
                "evidence": []
            }

        prompt = self.build_summary_prompt(
            query=query,
            evidence_results=evidence_results
        )

        summary = self.llm_service.generate(prompt)

        return {
            "subject_id": subject_id,
            "hadm_id": hadm_id,
            "query": query,
            "summary": summary,
            "retrieved_count": len(evidence_results),
            "evidence": evidence_results
        }