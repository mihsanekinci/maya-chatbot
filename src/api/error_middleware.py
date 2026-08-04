"""Yakalanmamış (beklenmeyen) her exception'ı, CORS header'ları korunacak
şekilde tek tip {"hata": ...} yanıtına çevirir.

Neden sadece @app.exception_handler(Exception) YETERLİ DEĞİL: Starlette,
`build_middleware_stack()` içinde Exception (veya durum kodu 500) için
kayıtlı handler'ları ExceptionMiddleware'in DEĞİL, en dıştaki
ServerErrorMiddleware'in `error_handler` parametresi olarak kurar:

    if key in (500, Exception):
        error_handler = value   # -> ServerErrorMiddleware'e gider
    else:
        exception_handlers[key] = value  # -> ExceptionMiddleware'e gider

ServerErrorMiddleware, CORSMiddleware'in DIŞINDA (route'tan daha uzakta)
çalışır. Yani @app.exception_handler(Exception) bir hata yakalayıp
düzgün bir JSONResponse üretse bile, bu yanıt CORSMiddleware'den hiç
geçmez — tarayıcı, eksik Access-Control-Allow-Origin header'ı yüzünden
bunu bir CORS hatası ("Failed to fetch") olarak gösterir, gerçek
{"hata": ...} mesajımızı hiç göremez.

Çözüm: kendi middleware'imizi CORSMiddleware'in İÇİNE (route'a daha
yakına) yerleştirip istisnayı CORSMiddleware'e hiç ulaşmadan, normal bir
Response'a çeviriyoruz — böylece CORSMiddleware bunu sıradan bir yanıt
sanıp header'larını ekliyor. Bunun için main.py'da bu middleware,
CORSMiddleware'den ÖNCE add_middleware() ile eklenmeli (Starlette
add_middleware en son ekleneni en dışa koyar).
"""

from __future__ import annotations

import logging

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse, Response

logger = logging.getLogger(__name__)


class CatchAllExceptionMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next) -> Response:
        try:
            return await call_next(request)
        except Exception:
            logger.exception(
                "Yakalanmamış hata: %s %s", request.method, request.url.path
            )
            return JSONResponse(
                status_code=500,
                content={"hata": "Beklenmeyen bir hata oluştu."},
            )
