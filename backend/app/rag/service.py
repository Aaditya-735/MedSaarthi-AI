"""Retrieval-Augmented Generation orchestration."""

from __future__ import annotations

from app.rag.retriever import retriever


class RAGService:
    """Retrieves trusted medical passages and formats them for the LLM."""

    def retrieve(self, query: str, top_k: int = 4) -> list[dict]:
        return retriever.search(query, top_k=top_k)

    def build_context(self, query: str, top_k: int = 4) -> tuple[str, list[dict]]:
        results = self.retrieve(query, top_k=top_k)
        if not results:
            return "No relevant trusted knowledge-base passage was retrieved.", []

        blocks = []
        for index, item in enumerate(results, start=1):
            blocks.append(
                f"[SOURCE {index}]\n"
                f"Title: {item['title']}\n"
                f"Organization: {item['organization']}\n"
                f"Topic: {item['topic']}\n"
                f"Content: {item['content']}\n"
                f"URL: {item['url']}"
            )

        return "\n\n".join(blocks), results

    @staticmethod
    def append_sources(response: str, results: list[dict]) -> str:
        """Append canonical source metadata instead of trusting model-generated URLs."""
        if not results:
            return response

        lines = ["\n\n## Sources"]
        seen = set()
        for item in results:
            key = item["url"]
            if key in seen:
                continue
            seen.add(key)
            lines.append(f"- {item['organization']} — [{item['title']}]({item['url']})")
        return response.rstrip() + "\n" + "\n".join(lines)


rag_service = RAGService()
