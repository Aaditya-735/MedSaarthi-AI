"""Lightweight BM25 retriever for MedSaarthi AI's trusted medical knowledge base.

This intentionally avoids a heavy vector database so the application remains
simple to deploy on Render. Retrieved passages are supplied to Gemini as
context; Gemini remains the generation layer.
"""

from __future__ import annotations

import json
import math
import re
from pathlib import Path
from typing import Any


_TOKEN_RE = re.compile(r"[a-zA-Z0-9]+")


class BM25Retriever:
    def __init__(self, documents: list[dict[str, Any]], k1: float = 1.5, b: float = 0.75):
        self.documents = documents
        self.k1 = k1
        self.b = b
        self.tokenized = [
            self._tokenize(
                f"{doc.get('title', '')} "
                f"{doc.get('topic', '')} "
                f"{doc.get('content', '')}"
            )
            for doc in documents
        ]
        self.doc_lengths = [len(tokens) for tokens in self.tokenized]
        self.avgdl = sum(self.doc_lengths) / max(len(self.doc_lengths), 1)
        self.idf = self._build_idf()

    @staticmethod
    def _tokenize(text: str) -> list[str]:
        return _TOKEN_RE.findall(text.lower())

    def _build_idf(self) -> dict[str, float]:
        df: dict[str, int] = {}
        for tokens in self.tokenized:
            for token in set(tokens):
                df[token] = df.get(token, 0) + 1

        n = len(self.documents)
        return {
            token: math.log(1 + (n - freq + 0.5) / (freq + 0.5))
            for token, freq in df.items()
        }

    def search(self, query: str, top_k: int = 4) -> list[dict[str, Any]]:
        query_tokens = self._tokenize(query)
        if not query_tokens:
            return []

        scores: list[tuple[float, int]] = []
        for index, tokens in enumerate(self.tokenized):
            if not tokens:
                continue

            frequencies: dict[str, int] = {}
            for token in tokens:
                frequencies[token] = frequencies.get(token, 0) + 1

            score = 0.0
            doc_len = self.doc_lengths[index]
            for token in query_tokens:
                if token not in frequencies:
                    continue
                tf = frequencies[token]
                idf = self.idf.get(token, 0.0)
                denominator = tf + self.k1 * (1 - self.b + self.b * doc_len / max(self.avgdl, 1))
                score += idf * (tf * (self.k1 + 1)) / denominator

            if score > 0:
                scores.append((score, index))

        scores.sort(reverse=True)
        results = []
        for score, index in scores[:top_k]:
            item = dict(self.documents[index])
            item["score"] = round(score, 4)
            results.append(item)
        return results


def load_retriever() -> BM25Retriever:
    data_path = Path(__file__).resolve().parents[2] / "data" / "medical_knowledge.json"
    with data_path.open("r", encoding="utf-8") as file:
        documents = json.load(file)
    return BM25Retriever(documents)


retriever = load_retriever()
