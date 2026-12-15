import os
from typing import List, Optional

import numpy as np
import torch
from sentence_transformers import SentenceTransformer

from app.config import settings


class EmbeddingService:
    """
    Loads and serves a sentence-transformer embedding model.

    This service is responsible for:
    1. configuring Hugging Face cache paths
    2. selecting CPU/GPU device
    3. loading the embedding model once
    4. converting text chunks into normalized vectors
    """

    _model: Optional[SentenceTransformer] = None
    _device: Optional[str] = None

    def __init__(self):
        self._configure_cache_dirs()

        if EmbeddingService._model is None:
            EmbeddingService._device = self._select_device()
            EmbeddingService._model = self._load_model()

        self.model = EmbeddingService._model
        self.device = EmbeddingService._device

    def _configure_cache_dirs(self) -> None:
        """
        Force Hugging Face / Transformers / Torch to use project-local cache.
        This avoids permission errors in /home/nl-biomed/.cache.
        """

        os.environ["HF_HOME"] = settings.HF_HOME
        os.environ["HUGGINGFACE_HUB_CACHE"] = settings.HUGGINGFACE_HUB_CACHE
        os.environ["TRANSFORMERS_CACHE"] = settings.TRANSFORMERS_CACHE
        os.environ["TORCH_HOME"] = settings.TORCH_HOME

        os.makedirs(settings.HF_HOME, exist_ok=True)
        os.makedirs(settings.HUGGINGFACE_HUB_CACHE, exist_ok=True)
        os.makedirs(settings.TRANSFORMERS_CACHE, exist_ok=True)
        os.makedirs(settings.TORCH_HOME, exist_ok=True)

    def _select_device(self) -> str:
        """
        Select embedding device.

        EMBEDDING_DEVICE options:
        - auto
        - cuda
        - cpu
        """

        requested_device = settings.EMBEDDING_DEVICE.lower()

        if requested_device == "cuda":
            if torch.cuda.is_available():
                return "cuda"
            return "cpu"

        if requested_device == "cpu":
            return "cpu"

        # auto mode
        return "cuda" if torch.cuda.is_available() else "cpu"

    def _load_model(self) -> SentenceTransformer:
        """
        Load the sentence-transformer model.
        """

        print(
            f"Loading embedding model: {settings.EMBEDDING_MODEL_NAME} "
            f"on device: {EmbeddingService._device}"
        )

        model = SentenceTransformer(
            settings.EMBEDDING_MODEL_NAME,
            device=EmbeddingService._device
        )

        return model

    def encode_texts(
        self,
        texts: List[str],
        normalize_embeddings: bool = True
    ) -> np.ndarray:
        """
        Convert a list of text strings into embeddings.

        Returns:
            np.ndarray with shape: (num_texts, embedding_dim)
            dtype: float32
        """

        if not texts:
            return np.empty((0, 0), dtype=np.float32)

        clean_texts = [
            text.strip()
            for text in texts
            if text and text.strip()
        ]

        if not clean_texts:
            return np.empty((0, 0), dtype=np.float32)

        embeddings = self.model.encode(
            clean_texts,
            batch_size=settings.EMBEDDING_BATCH_SIZE,
            convert_to_numpy=True,
            normalize_embeddings=normalize_embeddings,
            show_progress_bar=False
        )

        return embeddings.astype(np.float32)

    def encode_query(self, query: str) -> np.ndarray:
        """
        Convert one user query into a single embedding vector.

        Returns:
            np.ndarray with shape: (embedding_dim,)
        """

        embeddings = self.encode_texts([query], normalize_embeddings=True)

        if embeddings.shape[0] == 0:
            raise ValueError("Query text is empty and cannot be embedded.")

        return embeddings[0]

    def get_embedding_dimension(self) -> int:
        """
        Returns embedding dimension for the loaded model.
        Example: all-MiniLM-L6-v2 returns 384.
        """

        return self.model.get_sentence_embedding_dimension()

    def health_check(self) -> dict:
        """
        Simple check to verify embedding model is loaded and working.
        """

        test_texts = [
            "Patient had abnormal glucose level.",
            "Discharge note mentions pneumonia treatment."
        ]

        embeddings = self.encode_texts(test_texts)

        return {
            "status": "ok",
            "model_name": settings.EMBEDDING_MODEL_NAME,
            "device": self.device,
            "embedding_dimension": self.get_embedding_dimension(),
            "test_embedding_shape": list(embeddings.shape)
        }