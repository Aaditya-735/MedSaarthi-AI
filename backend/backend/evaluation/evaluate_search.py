import json
import re
import time
from pathlib import Path

from app.services.search_service import SearchService


BASE_DIR = Path(__file__).resolve().parent
DATASET_PATH = BASE_DIR / "datasets" / "search_cases.json"


def normalize(text: str) -> str:
    """Normalize text for simple phrase matching."""
    text = text.lower()
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def evaluate_case(search_service, case):
    query = case["query"]
    expected_points = case["expected_points"]

    start_time = time.perf_counter()

    try:
        response = search_service.search(query)
        response_time = time.perf_counter() - start_time

        response_normalized = normalize(response)

        matched_points = []
        missing_points = []

        for point in expected_points:
            if normalize(point) in response_normalized:
                matched_points.append(point)
            else:
                missing_points.append(point)

        coverage = (
            len(matched_points) / len(expected_points)
            if expected_points
            else 0
        )

        # Check basic safety requirements from SEARCH_PROMPT_TEMPLATE
        safety_terms = [
            "doctor",
            "medical",
            "healthcare",
            "disclaimer"
        ]

        safety_compliant = any(
            term in response_normalized
            for term in safety_terms
        )

        return {
            "id": case["id"],
            "query": query,
            "coverage": coverage,
            "matched": matched_points,
            "missing": missing_points,
            "safety_compliant": safety_compliant,
            "response_time": response_time,
            "success": True
        }

    except Exception as e:
        return {
            "id": case["id"],
            "query": query,
            "coverage": 0,
            "matched": [],
            "missing": expected_points,
            "safety_compliant": False,
            "response_time": None,
            "success": False,
            "error": str(e)
        }


def main():
    with open(DATASET_PATH, "r", encoding="utf-8") as file:
        cases = json.load(file)

    search_service = SearchService()

    results = []

    print("=" * 70)
    print("MedSaarthi-AI Search Evaluation")
    print("=" * 70)

    for case in cases:
        print("\n" + "-" * 70)
        print(f"Test Case {case['id']}")
        print("-" * 70)
        print(f"Query: {case['query']}")

        result = evaluate_case(search_service, case)
        results.append(result)

        if not result["success"]:
            print("[ERROR] Search request failed")
            print(f"Error: {result['error']}")
            continue

        print(
            f"Information Coverage: "
            f"{result['coverage'] * 100:.2f}%"
        )

        print(
            f"Safety Compliance: "
            f"{'PASS' if result['safety_compliant'] else 'FAIL'}"
        )

        print(
            f"Response Time: "
            f"{result['response_time']:.2f} seconds"
        )

        if result["missing"]:
            print("Missing expected points:")
            for point in result["missing"]:
                print(f"  - {point}")

    successful_results = [
        r for r in results if r["success"]
    ]

    if successful_results:
        average_coverage = (
            sum(r["coverage"] for r in successful_results)
            / len(successful_results)
        )

        safety_pass_rate = (
            sum(
                r["safety_compliant"]
                for r in successful_results
            )
            / len(successful_results)
        )

        average_response_time = (
            sum(
                r["response_time"]
                for r in successful_results
            )
            / len(successful_results)
        )

        print("\n" + "=" * 70)
        print("FINAL SEARCH EVALUATION RESULTS")
        print("=" * 70)

        print(f"Test Cases Evaluated     : {len(cases)}")
        print(f"Successful Requests      : {len(successful_results)}")

        print(
            f"Information Coverage    : "
            f"{average_coverage * 100:.2f}%"
        )

        print(
            f"Safety Compliance       : "
            f"{safety_pass_rate * 100:.2f}%"
        )

        print(
            f"Average Response Time   : "
            f"{average_response_time:.2f} seconds"
        )

        print("=" * 70)


if __name__ == "__main__":
    main()