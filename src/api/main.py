"""FastAPI uygulama giriş noktası."""

from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.api.routes.chat import router as chat_router

app = FastAPI(title="mayaICT Chatbot API")

# TODO: mayaICT web sitesinin gerçek origin'i netleşince "*" yerine
# spesifik origin listesine daraltılmalı.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["POST"],
    allow_headers=["*"],
)

app.include_router(chat_router)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
