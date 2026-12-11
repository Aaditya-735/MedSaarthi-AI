"""
MedSaarthi AI - RAG Retrieval Evaluation

Evaluates the actual BM25 retriever used by the project.

Metrics:
- Top-1 Accuracy: expected document ranked first.
- Top-4 Recall: expected document appears anywhere in top 4.
- Retrieval Success Rate: query returned at least one result.
- Average Retrieval Time.

This evaluates retrieval from the project's trusted medical knowledge base.
It does not evaluate Gemini generation quality.
"""

import json
import time
from pathlib import Path

from app.rag.retriever import retriever


BASE_DIR = Path(__file__).resolve().parent
DATASET_PATH = BASE_DIR / "datasets" / "rag_cases.json"


def load_cases() -> list[dict]:
    with DATASET_PATH.open("r", encoding="utf-8") as file:
        return json.load(file)


def main() -> None:
    cases = load_cases()

    top1_correct = 0
    top4_correct = 0
    retrieval_success = 0
    retrieval_times = []

    print("=" * 70)
    print("MedSaarthi-AI RAG Retrieval Evaluation")
    print("=" * 70)
    print(f"Test cases: {len(cases)}")
    print("Retriever: BM25")
    print("Top-K: 4")

    for case in cases:
        print("\n" + "-" * 70)
        print(f"Test Case {case['id']}")
        print("-" * 70)
        print(f"Query            : {case['query']}")
        print(f"Expected document: {case['expected_doc']}")

        start = time.perf_counter()
        results = retriever.search(case["query"], top_k=4)
        elapsed = time.perf_counter() - start
        retrieval_times.append(elapsed)

        returned_ids = [item.get("id") for item in results]

        if results:
            retrieval_success += 1

        top1_pass = bool(results) and returned_ids[0] == case["expected_doc"]
        top4_pass = case["expected_doc"] in returned_ids

        if top1_pass:
            top1_correct += 1

        if top4_pass:
            top4_correct += 1

        print(f"Retrieved        : {returned_ids}")
        print(f"Top-1            : {'PASS' if top1_pass else 'FAIL'}")
        print(f"Top-4            : {'PASS' if top4_pass else 'FAIL'}")
        print(f"Retrieval time   : {elapsed * 1000:.2f} ms")

        if results:
            print("\nRanking:")
            for rank, item in enumerate(results, start=1):
                print(
                    f"  {rank}. {item.get('id')} "
                    f"| {item.get('title')} "
                    f"| score={item.get('score')}"
                )

    total = len(cases)
    avg_time = (
        sum(retrieval_times) / len(retrieval_times)
        if retrieval_times
        else 0
    )

    print("\n" + "=" * 70)
    print("FINAL RAG EVALUATION RESULTS")
    print("=" * 70)
    print(f"Test Cases             : {total}")
    print(f"Retrieval Success      : {retrieval_success}/{total}")
    print(f"Top-1 Accuracy         : {top1_correct / total * 100:.2f}%")
    print(f"Top-4 Recall           : {top4_correct / total * 100:.2f}%")
    print(f"Average Retrieval Time : {avg_time * 1000:.2f} ms")
    print("=" * 70)


if __name__ == "__main__":
    main()
