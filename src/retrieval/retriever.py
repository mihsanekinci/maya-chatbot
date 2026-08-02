"""numpy tabanlı basit vector store: embedding + kosinüs benzerliği arama.

data/vector_store/embeddings.npy ve chunks.json, Faz 1 verisi toplanıp
işlendikten sonra ayrı bir indexleme script'i tarafından üretilecek
(henüz yazılmadı — ham veri olmadan indexlenecek bir şey yok).
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from src.processing.schema import SourceTaggedChunk

DEFAULT_VECTOR_STORE_DIR = Path("data/vector_store")


@dataclass
class RetrievedChunk:
    chunk: SourceTaggedChunk
    score: float


class Retriever:
    def __init__(self, vector_store_dir: Path = DEFAULT_VECTOR_STORE_DIR):
        self._embeddings_path = vector_store_dir / "embeddings.npy"
        self._chunks_path = vector_store_dir / "chunks.json"
        self._embeddings: np.ndarray | None = None
        self._chunks: list[SourceTaggedChunk] = []

    def load(self) -> None:
        if not self._embeddings_path.exists() or not self._chunks_path.exists():
            raise FileNotFoundError(
                "Vector store bulunamadı. Önce indexleme adımını çalıştırın "
                f"({self._embeddings_path}, {self._chunks_path})."
            )
        self._embeddings = np.load(self._embeddings_path)
        with open(self._chunks_path, encoding="utf-8") as f:
            raw_chunks = json.load(f)
        self._chunks = [SourceTaggedChunk(**item) for item in raw_chunks]

    def search(self, query_embedding: np.ndarray, top_k: int = 5) -> list[RetrievedChunk]:
        if self._embeddings is None:
            raise RuntimeError("Önce Retriever.load() çağrılmalı.")

        # embed_passages/embed_query çıktıları zaten normalize edildiği
        # için nokta çarpımı kosinüs benzerliğine eşittir.
        scores = self._embeddings @ query_embedding
        top_indices = np.argsort(-scores)[:top_k]
        return [
            RetrievedChunk(chunk=self._chunks[i], score=float(scores[i]))
            for i in top_indices
        ]
