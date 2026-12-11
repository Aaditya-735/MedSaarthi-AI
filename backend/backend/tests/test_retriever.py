import json
from pathlib import Path

from app.rag.retriever import BM25Retriever, retriever

DOCS = [
    {"id": "a", "title": "Hypertension", "topic": "blood pressure",
     "content": "High blood pressure raises stroke risk."},
    {"id": "b", "title": "Diabetes", "topic": "blood sugar",
     "content": "Diabetes affects insulin and blood glucose."},
]


def test_most_relevant_document_ranks_first():
    r = BM25Retriever(DOCS)
    results = r.search("what is insulin")
    assert results[0]["id"] == "b"


def test_scores_are_sorted_descending():
    scores = [x["score"] for x in retriever.search("blood pressure diabetes", top_k=4)]
    assert scores == sorted(scores, reverse=True)


def test_top_k_is_respected():
    assert len(retriever.search("diabetes", top_k=2)) <= 2


def test_empty_or_unmatched_query_returns_nothing():
    assert retriever.search("") == []
    assert retriever.search("zzzzqqqq") == []


def test_retrieval_quality_does_not_regress():
    """Same metric as evaluation/evaluate_rag.py, enforced as a test."""
    path = Path(__file__).resolve().parents[1] / "evaluation" / "datasets" / "rag_cases.json"
    cases = json.loads(path.read_text(encoding="utf-8"))
    top1 = top4 = 0
    for case in cases:
        ids = [d["id"] for d in retriever.search(case["query"], top_k=4)]
        top1 += bool(ids) and ids[0] == case["expected_doc"]
        top4 += case["expected_doc"] in ids
    assert top1 / len(cases) >= 0.90
    assert top4 / len(cases) >= 0.95
