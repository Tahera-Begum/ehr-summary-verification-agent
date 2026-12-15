import json
import re
from typing import Dict, Any, List

from app.services.llm_service import LLMService


class ClaimExtractionService:
    """
    Extracts atomic clinical claims from a generated patient summary.

    An atomic claim is one short, verifiable statement.

    Example:
    Summary sentence:
    "The patient was admitted for pneumonia and treated with antibiotics."

    Atomic claims:
    1. The patient was admitted for pneumonia.
    2. The patient was treated with antibiotics.
    """

    def __init__(self):
        self.llm_service = LLMService()

    def build_claim_extraction_prompt(self, summary: str) -> str:
        return f"""
You are a clinical claim extraction assistant.

Your task is to extract atomic, verifiable clinical claims from the patient summary below.

Rules:
1. Extract only factual clinical claims.
2. Each claim should be short and independently verifiable.
3. Do not include headings.
4. Do not include vague statements.
5. Do not invent new information.
6. If a sentence contains multiple facts, split it into multiple claims.
7. Return ONLY valid JSON.
8. The JSON must be an object with a single key called "claims".
9. "claims" must be a list of strings.

Example output:
{{
  "claims": [
    "The patient was admitted for pneumonia.",
    "The patient was treated with antibiotics.",
    "The patient had elevated creatinine during admission."
  ]
}}

Patient summary:
{summary}
""".strip()

    def _extract_json_from_response(self, response: str) -> Dict[str, Any]:
        """
        Tries to parse JSON from the LLM response.
        Handles cases where the model wraps JSON in markdown.
        """

        if not response or not response.strip():
            return {"claims": []}

        cleaned = response.strip()

        # Remove markdown JSON fences if present
        cleaned = cleaned.replace("```json", "").replace("```", "").strip()

        try:
            return json.loads(cleaned)
        except json.JSONDecodeError:
            pass

        # Fallback: try to find the first JSON object in the response
        match = re.search(r"\{.*\}", cleaned, re.DOTALL)
        if match:
            try:
                return json.loads(match.group(0))
            except json.JSONDecodeError:
                pass

        return {"claims": []}

    def extract_claims(self, summary: str) -> Dict[str, Any]:
        if not summary or not summary.strip():
            return {
                "claim_count": 0,
                "claims": []
            }

        prompt = self.build_claim_extraction_prompt(summary)
        response = self.llm_service.generate(prompt)

        parsed = self._extract_json_from_response(response)

        claims = parsed.get("claims", [])

        if not isinstance(claims, list):
            claims = []

        clean_claims: List[str] = []

        for claim in claims:
            if isinstance(claim, str) and claim.strip():
                clean_claims.append(claim.strip())

        return {
            "claim_count": len(clean_claims),
            "claims": clean_claims
        }