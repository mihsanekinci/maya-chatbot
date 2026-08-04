"""Claude API entegrasyonu: retrieval sonucundaki chunk'ları alıp
sadece o bağlama dayanan bir cevap üretir."""

from __future__ import annotations

from pathlib import Path

import anthropic

from src.config.settings import get_settings
from src.retrieval.retriever import RetrievedChunk

SYSTEM_PROMPT_PATH = Path(__file__).parent / "prompts" / "system_prompt.md"


def _format_context(chunks: list[RetrievedChunk]) -> str:
    blocks = []
    for retrieved in chunks:
        chunk = retrieved.chunk
        blocks.append(f"[Kaynak: {chunk.source} | {chunk.url}]\n{chunk.text}")
    return "\n\n---\n\n".join(blocks)


def _extract_text(response: anthropic.types.Message) -> str:
    """response.content[0] her zaman metin bloğu değildir — extended
    thinking açıkken ilk eleman ThinkingBlock olabilir (.text yok,
    AttributeError). Bunun yerine content listesinde type == "text"
    olan ilk bloğu arıyoruz."""
    for block in response.content:
        if getattr(block, "type", None) == "text":
            return block.text

    block_types = [getattr(block, "type", None) for block in response.content]
    raise RuntimeError(
        f"Claude API yanıtında metin bloğu bulunamadı (gelen tipler: {block_types})."
    )


class GenerationClient:
    def __init__(self):
        settings = get_settings()
        self._model = settings.claude_model
        self._client = anthropic.Anthropic(api_key=settings.anthropic_api_key)
        self._system_prompt = SYSTEM_PROMPT_PATH.read_text(encoding="utf-8")

    def answer(self, question: str, context_chunks: list[RetrievedChunk]) -> str:
        context = _format_context(context_chunks)
        user_message = f"BAĞLAM:\n{context}\n\nSORU:\n{question}"

        response = self._client.messages.create(
            model=self._model,
            max_tokens=1024,
            system=self._system_prompt,
            messages=[{"role": "user", "content": user_message}],
        )
        return _extract_text(response)
