"""Bellek-içi, bağımlılıksız basit rate limiting.

Tek process'te çalışan bir pilot/demo için yeterli. Sunucu yeniden
başlatılırsa sayaçlar sıfırlanır — Faz 3'te gerçek deploy'da
Redis vb. ile büyütülebilir, şimdi gerekmiyor (bkz. docs/karar-notlari.md).
"""

from __future__ import annotations

import time
from collections import defaultdict

from fastapi import HTTPException, Request

DEFAULT_MAX_REQUESTS = 20
DEFAULT_WINDOW_SECONDS = 60.0


class RateLimiter:
    def __init__(
        self,
        max_requests: int = DEFAULT_MAX_REQUESTS,
        window_seconds: float = DEFAULT_WINDOW_SECONDS,
    ):
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self._log: dict[str, list[float]] = defaultdict(list)

    def check(self, client_id: str) -> bool:
        """client_id bu istekle birlikte limit içindeyse True döner ve
        isteği sayar; limit aşıldıysa False döner (istek sayılmaz)."""
        now = time.monotonic()
        timestamps = self._log[client_id]
        timestamps[:] = [t for t in timestamps if now - t < self.window_seconds]

        if len(timestamps) >= self.max_requests:
            return False

        timestamps.append(now)
        return True


_default_limiter = RateLimiter()


def enforce_rate_limit(request: Request) -> None:
    """FastAPI dependency'si — /health bu dependency'yi kullanmadığı için
    limitin tamamen dışında kalır."""
    client_id = request.client.host if request.client else "unknown"
    if not _default_limiter.check(client_id):
        raise HTTPException(
            status_code=429,
            detail="Çok fazla istek gönderdiniz, lütfen biraz bekleyin.",
        )
