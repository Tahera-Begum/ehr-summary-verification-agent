from typing import Optional, Dict, Any, List

import faiss
import numpy as np

from sqlalchemy.orm import Session

from app.services.rag_context_service import RagContextService
from app.services.embedding_service import EmbeddingService


class VectorSearchService:
    """
    Builds a patient/admission-specific FAISS index in memory
    and retrieves the most relevant unique RAG chunks for a user query.

    MVP design:
    - Build index per request
    - Use patient/admission-specific chunks only
    - Use normalized embeddings + inner product similarity
    - Deduplicate near-identical evidence results
    """

    def __init__(self, db: Session):
        self.db = db
        self.rag_context_service = RagContextService(db)
        self.embedding_service = EmbeddingService()

    @staticmethod
    def _normalize_text_for_dedup(text: str) -> str:
        """
        Creates a simple normalized text key so duplicate reports/notes
        do not appear multiple times in retrieved evidence.
        """
        if not text:
            return ""

        normalized = " ".join(str(text).lower().split())

        # Use enough text to identify duplicate reports without being too large.
        return normalized[:1200]

    def search_patient_context(
        self,
        subject_id: int,
        query: str,
        hadm_id: Optional[int] = None,
        top_k: int = 8,
        candidate_limit: int = 300,
    ) -> Dict[str, Any]:

        if not query or not query.strip():
            raise ValueError("Query cannot be empty.")

        rag_context = self.rag_context_service.build_rag_chunks(
            subject_id=subject_id,
            hadm_id=hadm_id,
            limit=candidate_limit
        )

        chunks = rag_context.get("chunks", [])

        if not chunks:
            return {
                "subject_id": subject_id,
                "hadm_id": hadm_id,
                "query": query,
                "candidate_count": 0,
                "retrieved_count": 0,
                "results": []
            }

        texts = [chunk["text"] for chunk in chunks]

        chunk_embeddings = self.embedding_service.encode_texts(
            texts,
            normalize_embeddings=True
        )

        if chunk_embeddings.shape[0] == 0:
            return {
                "subject_id": subject_id,
                "hadm_id": hadm_id,
                "query": query,
                "candidate_count": len(chunks),
                "retrieved_count": 0,
                "results": []
            }

        embedding_dim = chunk_embeddings.shape[1]

        index = faiss.IndexFlatIP(embedding_dim)
        index.add(chunk_embeddings)

        query_embedding = self.embedding_service.encode_query(query)
        query_embedding = np.expand_dims(query_embedding, axis=0).astype(np.float32)

        # Search more than top_k so that after deduplication we still have enough unique results.
        search_k = min(len(chunks), max(top_k * 4, top_k))

        scores, indices = index.search(query_embedding, search_k)

        results: List[Dict[str, Any]] = []
        seen_text_keys = set()
        seen_chunk_ids = set()

        for raw_rank, idx in enumerate(indices[0]):
            if idx < 0:
                continue

            chunk = chunks[int(idx)]
            chunk_id = chunk.get("chunk_id")
            text = chunk.get("text", "")

            text_key = self._normalize_text_for_dedup(text)

            if chunk_id in seen_chunk_ids:
                continue

            if text_key and text_key in seen_text_keys:
                continue

            seen_chunk_ids.add(chunk_id)

            if text_key:
                seen_text_keys.add(text_key)

            results.append({
                "rank": len(results) + 1,
                "score": float(scores[0][raw_rank]),
                "chunk_id": chunk["chunk_id"],
                "text": chunk["text"],
                "metadata": chunk["metadata"]
            })

            if len(results) >= top_k:
                break

        return {
            "subject_id": subject_id,
            "hadm_id": hadm_id,
            "query": query,
            "candidate_count": len(chunks),
            "retrieved_count": len(results),
            "results": results
        }
