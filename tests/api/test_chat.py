from unittest.mock import MagicMock, patch

import anthropic
import pytest
from fastapi.testclient import TestClient

from src.api.main import app
from src.api.rate_limit import _default_limiter
from src.processing.schema import SourceTaggedChunk
from src.retrieval.retriever import RetrievedChunk


@pytest.fixture(autouse=True)
def _reset_rate_limiter():
    original_max_requests = _default_limiter.max_requests
    _default_limiter._log.clear()
    yield
    _default_limiter._log.clear()
    _default_limiter.max_requests = original_max_requests


def _make_retrieved_chunk(url: str, title: str, category: str) -> RetrievedChunk:
    chunk = SourceTaggedChunk(
        id="maya-ict-site:test:0",
        source="maya-ict-site",
        url=url,
        title=title,
        category=category,
        text="örnek metin",
        fetched_at="2026-08-03T00:00:00+00:00",
    )
    return RetrievedChunk(chunk=chunk, score=0.9)


def test_health_endpoint_returns_ok():
    client = TestClient(app)
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_chat_rejects_empty_soru_with_unified_error_shape():
    client = TestClient(app)
    response = client.post("/chat", json={"soru": ""})
    assert response.status_code == 422
    assert set(response.json().keys()) == {"hata"}


def test_chat_rejects_missing_soru():
    client = TestClient(app)
    response = client.post("/chat", json={})
    assert response.status_code == 422
    assert "hata" in response.json()


def test_chat_returns_answer_and_deduplicated_sources():
    client = TestClient(app)

    mock_embedder = MagicMock()
    mock_embedder.embed_query.return_value = "fake-embedding"

    mock_retriever = MagicMock()
    mock_retriever.search.return_value = [
        _make_retrieved_chunk("https://mayaict.com.tr/hakkimizda/", "Hakkımızda", "Hakkımızda"),
        _make_retrieved_chunk("https://mayaict.com.tr/hakkimizda/", "Hakkımızda", "Hakkımızda"),
        _make_retrieved_chunk("https://mayaict.com.tr/iletisim/", "İletişim", "İletişim"),
    ]

    mock_generation_client = MagicMock()
    mock_generation_client.answer.return_value = "mayaICT 1998 yılında kurulmuştur."

    with patch(
        "src.api.routes.chat._get_pipeline",
        return_value=(mock_embedder, mock_retriever, mock_generation_client),
    ):
        response = client.post("/chat", json={"soru": "mayaICT hangi yıl kuruldu?"})

    assert response.status_code == 200
    body = response.json()
    assert body["cevap"] == "mayaICT 1998 yılında kurulmuştur."
    assert len(body["kaynaklar"]) == 2
    urls = {k["url"] for k in body["kaynaklar"]}
    assert urls == {
        "https://mayaict.com.tr/hakkimizda/",
        "https://mayaict.com.tr/iletisim/",
    }


def test_chat_returns_empty_kaynaklar_when_answer_declines_to_answer():
    client = TestClient(app)

    mock_embedder = MagicMock()
    mock_retriever = MagicMock()
    mock_retriever.search.return_value = [
        _make_retrieved_chunk("https://mayaict.com.tr/politikalarimiz/", "Politikalarımız", "Politikalarımız"),
    ]

    mock_generation_client = MagicMock()
    mock_generation_client.answer.return_value = (
        "Bu konuda elimde doğrulanmış bilgi yok. Bağlamda gizlilik "
        "politikasıyla ilgili bir bilgi bulunmamaktadır."
    )

    with patch(
        "src.api.routes.chat._get_pipeline",
        return_value=(mock_embedder, mock_retriever, mock_generation_client),
    ):
        response = client.post("/chat", json={"soru": "mayaICT'nin gizlilik politikası nedir?"})

    assert response.status_code == 200
    assert response.json()["kaynaklar"] == []


def test_chat_decline_detection_is_turkish_case_insensitive():
    client = TestClient(app)

    mock_embedder = MagicMock()
    mock_retriever = MagicMock()
    mock_retriever.search.return_value = [
        _make_retrieved_chunk("https://mayaict.com.tr/politikalarimiz/", "Politikalarımız", "Politikalarımız"),
    ]

    mock_generation_client = MagicMock()
    # Büyük harfli "İ" -> tr_casefold olmadan .lower() ile "i̇" üretir ve
    # eşleşmeyi bozar; bu test tam da o Türkçe casefold hatasını yakalar.
    mock_generation_client.answer.return_value = "BU KONUDA ELİMDE DOĞRULANMIŞ BİLGİ YOK."

    with patch(
        "src.api.routes.chat._get_pipeline",
        return_value=(mock_embedder, mock_retriever, mock_generation_client),
    ):
        response = client.post("/chat", json={"soru": "test"})

    assert response.json()["kaynaklar"] == []


def test_chat_returns_502_with_unified_error_shape_on_anthropic_error():
    client = TestClient(app)

    mock_embedder = MagicMock()
    mock_retriever = MagicMock()
    mock_retriever.search.return_value = []

    mock_generation_client = MagicMock()
    mock_generation_client.answer.side_effect = anthropic.APIConnectionError(request=MagicMock())

    with patch(
        "src.api.routes.chat._get_pipeline",
        return_value=(mock_embedder, mock_retriever, mock_generation_client),
    ):
        response = client.post("/chat", json={"soru": "test"})

    assert response.status_code == 502
    assert set(response.json().keys()) == {"hata"}


def test_unhandled_exception_returns_unified_error_shape_with_cors_headers():
    # Gerçek prod hatasını simüle ediyoruz: generation katmanında
    # beklenmeyen bir AttributeError (extended thinking ile content[0]
    # bir ThinkingBlock olduğunda oluşan hata gibi) — anthropic.APIError
    # DEĞİL, ele alınmamış bir istisna. CatchAllExceptionMiddleware
    # yakalamalı VE CORSMiddleware'in dışında kalmadığı için yanıt
    # Access-Control-Allow-Origin header'ı taşımalı (bkz.
    # src/api/error_middleware.py).
    client = TestClient(app)

    mock_embedder = MagicMock()
    mock_retriever = MagicMock()
    mock_retriever.search.return_value = []

    mock_generation_client = MagicMock()
    mock_generation_client.answer.side_effect = AttributeError(
        "'ThinkingBlock' object has no attribute 'text'"
    )

    with patch(
        "src.api.routes.chat._get_pipeline",
        return_value=(mock_embedder, mock_retriever, mock_generation_client),
    ):
        response = client.post(
            "/chat",
            json={"soru": "test"},
            headers={"origin": "http://localhost:5500"},
        )

    assert response.status_code == 500
    assert response.json() == {"hata": "Beklenmeyen bir hata oluştu."}
    assert response.headers.get("access-control-allow-origin") == "http://localhost:5500"


def test_chat_is_rate_limited_after_threshold():
    client = TestClient(app)

    mock_embedder = MagicMock()
    mock_retriever = MagicMock()
    mock_retriever.search.return_value = []
    mock_generation_client = MagicMock()
    mock_generation_client.answer.return_value = "cevap"

    _default_limiter.max_requests = 2

    with patch(
        "src.api.routes.chat._get_pipeline",
        return_value=(mock_embedder, mock_retriever, mock_generation_client),
    ):
        assert client.post("/chat", json={"soru": "1"}).status_code == 200
        assert client.post("/chat", json={"soru": "2"}).status_code == 200
        third = client.post("/chat", json={"soru": "3"})

    assert third.status_code == 429
    assert set(third.json().keys()) == {"hata"}


def test_health_endpoint_is_not_rate_limited():
    client = TestClient(app)
    _default_limiter.max_requests = 1
    _default_limiter.check("testclient")  # limiti doldur

    response = client.get("/health")

    assert response.status_code == 200
