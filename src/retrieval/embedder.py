"""Yerel, çok dilli embedding modeli sarmalayıcısı (intfloat/multilingual-e5-base).

E5 ailesi modeller, embedding kalitesi için metnin başına "query: " veya
"passage: " öneki eklenmesini bekler (modelin kendi eğitim formatı) — bu
önek atlanırsa retrieval kalitesi ciddi düşer.
Bkz. https://huggingface.co/intfloat/multilingual-e5-base
"""

from __future__ import annotations

import numpy as np
from sentence_transformers import SentenceTransformer

from src.config.settings import get_settings


class Embedder:
    def __init__(self, model_name: str | None = None):
        settings = get_settings()
        self._model = SentenceTransformer(model_name or settings.embedding_model_name)

    def embed_passages(self, texts: list[str]) -> np.ndarray:
        """İndexleme aşamasında, vector store'a yazılacak chunk'lar için."""
        prefixed = [f"passage: {t}" for t in texts]
        return np.asarray(self._model.encode(prefixed, normalize_embeddings=True))

    def embed_query(self, text: str) -> np.ndarray:
        """Arama aşamasında, kullanıcı sorusu için."""
        embedding = self._model.encode([f"query: {text}"], normalize_embeddings=True)
        return np.asarray(embedding[0])
