"""FastAPI uygulama giriş noktası."""

from __future__ import annotations

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from src.api.error_middleware import CatchAllExceptionMiddleware
from src.api.routes.chat import router as chat_router

app = FastAPI(title="mayaICT Chatbot API")

# ÖNEMLİ SIRALAMA: Starlette add_middleware() en son eklenen middleware'i
# EN DIŞA koyar. CatchAllExceptionMiddleware'in yakaladığı hatalara da
# CORS header'ı eklenebilmesi için CORSMiddleware onun DIŞINDA olmalı —
# bu yüzden CatchAllExceptionMiddleware ÖNCE, CORSMiddleware SONRA
# ekleniyor (bkz. src/api/error_middleware.py'deki gerekçe).
app.add_middleware(CatchAllExceptionMiddleware)

# Faz 3'te mayaICT'nin gerçek site origin'i netleşince buraya eklenecek;
# şimdilik yerel geliştirme/test için localhost + 127.0.0.1, her port
# (allow_origins sabit string eşleşmesi istediği için port'u değişken
# tutmak yalnızca regex ile mümkün).
app.add_middleware(
    CORSMiddleware,
    allow_origin_regex=r"^https?://(localhost|127\.0\.0\.1)(:\d+)?$",
    allow_methods=["POST"],
    allow_headers=["*"],
)

app.include_router(chat_router)


# Tüm hata gövdelerini tek bir şekle ({"hata": str}) normalize ediyoruz —
# başarılı cevap zaten Türkçe alan adlarıyla (cevap/kaynaklar) tasarlandı,
# FastAPI'nin varsayılan İngilizce {"detail": ...} formatı widget'ın iki
# ayrı hata şekli ele almasını gerektirirdi.
#
# NOT: Burada bilerek @app.exception_handler(Exception) YOK — Starlette
# bunu CORSMiddleware'in dışına (ServerErrorMiddleware'e) kurduğu için
# ürettiği yanıt CORS header'sız kalırdı. Beklenmeyen hatalar artık
# CatchAllExceptionMiddleware tarafından (CORS'un içinde) yakalanıyor.
@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException) -> JSONResponse:
    return JSONResponse(status_code=exc.status_code, content={"hata": str(exc.detail)})


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    return JSONResponse(
        status_code=422,
        content={"hata": "Geçersiz istek. 'soru' alanı zorunlu ve boş olamaz."},
    )


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
