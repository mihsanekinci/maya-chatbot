"""Chatbot'un dış dünyaya açılan tek endpoint'i: soru al, RAG ile cevapla."""

from __future__ import annotations

from fastapi import APIRouter
from pydantic import BaseModel

from src.generation.client import GenerationClient
from src.retrieval.embedder import Embedder
from src.retrieval.retriever import Retriever

router = APIRouter()


class ChatRequest(BaseModel):
    question: str


class ChatResponse(BaseModel):
    answer: str


# NOT: Retriever/Embedder/GenerationClient burada modül seviyesinde değil,
# ilk istek geldiğinde (lazy) kurulur — çünkü data/vector_store henüz
# üretilmedi (Faz 1 verisi toplanmadan indexlenecek bir şey yok).
_embedder: Embedder | None = None
_retriever: Retriever | None = None
_generation_client: GenerationClient | None = None


def _get_pipeline() -> tuple[Embedder, Retriever, GenerationClient]:
    global _embedder, _retriever, _generation_client
    if _embedder is None:
        _embedder = Embedder()
        _retriever = Retriever()
        _retriever.load()
        _generation_client = GenerationClient()
    assert _retriever is not None and _generation_client is not None
    return _embedder, _retriever, _generation_client


@router.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest) -> ChatResponse:
    embedder, retriever, generation_client = _get_pipeline()

    query_embedding = embedder.embed_query(request.question)
    retrieved_chunks = retriever.search(query_embedding)
    answer = generation_client.answer(request.question, retrieved_chunks)

    return ChatResponse(answer=answer)
