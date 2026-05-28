import logging
import os

import numpy as np
from typing import Any

logger = logging.getLogger(__name__)

# Use HuggingFace mirror for users in China
os.environ.setdefault("HF_ENDPOINT", "https://hf-mirror.com")

_VECTOR_STORE = None


def get_store():
    global _VECTOR_STORE
    if _VECTOR_STORE is None:
        _VECTOR_STORE = _VectorStore()
    return _VECTOR_STORE


class _VectorStore:
    def __init__(self):
        self._model = None

    def _load(self):
        if self._model is not None:
            return
        try:
            from sentence_transformers import SentenceTransformer
            self._model = SentenceTransformer("all-MiniLM-L6-v2")
            logger.info("Embedding model loaded")
        except Exception as e:
            logger.warning("Embedding model 加载失败，将跳过向量检索: %s", e)
            self._model = False  # sentinel

    def search(self, query: str, entries: list[dict[str, Any]], k: int = 8) -> list[dict[str, Any]]:
        if not entries or not query.strip():
            return entries

        self._load()
        if self._model is False:
            return entries

        try:
            texts = [e["text"] for e in entries]
            q_vec = self._model.encode([query], normalize_embeddings=True)
            e_vecs = self._model.encode(texts, normalize_embeddings=True)

            scores = q_vec @ e_vecs.T
            top_k = min(k, len(entries))
            indices = np.argsort(scores[0])[::-1][:top_k]

            return [entries[idx] for idx in indices]
        except Exception as e:
            logger.warning("向量检索失败，回退到全量检索: %s", e)
            return entries
