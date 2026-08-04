"""Chatbot'un dış dünyaya açılan tek endpoint'i: soru al, RAG ile cevapla."""

from __future__ import annotations

import anthropic
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from src.api.rate_limit import enforce_rate_limit
from src.generation.client import GenerationClient
from src.processing.cleaner import tr_casefold
from src.retrieval.embedder import Embedder
from src.retrieval.retriever import Retriever

router = APIRouter()

# system_prompt.md'nin kural #2'sinde Claude'a dikte edilen sabit ifade.
# Cevap bu ifadeyi içeriyorsa, retrieval'ın döndürdüğü chunk'lar aslında
# soruyu cevaplamamış demektir — widget'ın "kaynak yoksa footer gösterme"
# gibi tek bir basit kuralla çalışabilmesi için kaynaklar boş dönülür
# (retrieval/generation katmanlarına dokunulmadan, sadece response
# assembly aşamasında).
_NO_INFO_MARKER = tr_casefold("elimde doğrulanmış bilgi yok")


def _answer_declines_to_answer(answer: str) -> bool:
    return _NO_INFO_MARKER in tr_casefold(answer)


class ChatRequest(BaseModel):
    soru: str = Field(..., min_length=1)
    history: list = Field(default_factory=list)
    # TODO(Faz 3): multi-turn hafıza için ayrılmış alan, bu fazda
    # backend tarafından okunmuyor/işlenmiyor.


class KaynakInfo(BaseModel):
    url: str
    baslik: str | None = None
    kategori: str | None = None


class ChatResponse(BaseModel):
    cevap: str
    kaynaklar: list[KaynakInfo]


# NOT: Retriever/Embedder/GenerationClient modül seviyesinde değil, ilk
# istek geldiğinde (lazy) kurulur — ağır model yükleme işini sunucu
# başlatma anından ayırmak için.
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


def _build_kaynaklar(retrieved_chunks) -> list[KaynakInfo]:
    kaynaklar: list[KaynakInfo] = []
    seen_urls: set[str] = set()
    for retrieved in retrieved_chunks:
        chunk = retrieved.chunk
        if chunk.url in seen_urls:
            continue
        seen_urls.add(chunk.url)
        kaynaklar.append(KaynakInfo(url=chunk.url, baslik=chunk.title, kategori=chunk.category))
    return kaynaklar


@router.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest, _: None = Depends(enforce_rate_limit)) -> ChatResponse:
    embedder, retriever, generation_client = _get_pipeline()

    query_embedding = embedder.embed_query(request.soru)
    retrieved_chunks = retriever.search(query_embedding)

    try:
        answer = generation_client.answer(request.soru, retrieved_chunks)
    except anthropic.APIError as exc:
        raise HTTPException(
            status_code=502,
            detail="Şu anda cevap üretilemiyor, lütfen daha sonra tekrar deneyin.",
        ) from exc

    kaynaklar = [] if _answer_declines_to_answer(answer) else _build_kaynaklar(retrieved_chunks)
    return ChatResponse(cevap=answer, kaynaklar=kaynaklar)
