"""RAG pipeline'ını (retrieval + generation) uçtan uca terminalde test
etmek için CLI aracı.

Kullanım:
    python -m src.cli_test

Soru sorun; çıkmak için boş satır veya 'exit' yazın. ANTHROPIC_API_KEY
.env dosyasında tanımlı olmalı (bkz. .env.example).
"""

from __future__ import annotations

import sys

from src.generation.client import GenerationClient
from src.retrieval.embedder import Embedder
from src.retrieval.retriever import Retriever


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    print("mayaICT Chatbot — CLI test aracı")
    print("Çıkmak için boş satır veya 'exit' yazın.\n")

    embedder = Embedder()
    retriever = Retriever()
    retriever.load()
    generation_client = GenerationClient()

    while True:
        try:
            question = input("Soru: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break

        if not question or question.lower() in {"exit", "quit"}:
            break

        query_embedding = embedder.embed_query(question)
        results = retriever.search(query_embedding, top_k=5)

        print("\n[Kullanılan kaynaklar]")
        for r in results:
            print(f"  - {r.chunk.id} (skor={r.score:.4f}) -> {r.chunk.url}")

        answer = generation_client.answer(question, results)
        print(f"\n[Cevap]\n{answer}\n")
        print("-" * 80)


if __name__ == "__main__":
    main()
