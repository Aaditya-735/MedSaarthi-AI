import json
import re
import time
from pathlib import Path

from app.ai.prompt_manager import PromptManager
from app.ai.gemini_client import GeminiClient
from app.ai.formatter import formatter


def load_cases():
    path = (
        Path(__file__).parent
        / "datasets"
        / "report_cases.json"
    )

    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)


def analyze_report(report_text, prompt_manager, gemini_client):
    prompt = prompt_manager.build_report_prompt(
        report_text=report_text
    )

    start = time.perf_counter()

    response = gemini_client.generate_response(prompt)

    elapsed = time.perf_counter() - start

    formatted_response = formatter.format_report_response(
        response
    )

    return formatted_response, elapsed


def contains_case_insensitive(text, value):
    return value.lower() in text.lower()


def evaluate_case(case, response):
    expected_findings = case["expected_findings"]
    expected_normal = case["expected_normal"]

    finding_results = []

    for finding in expected_findings:
        test_name = finding["test"]
        expected_value = finding["value"]
        expected_status = finding["status"]

        text = response.lower()

        test_found = test_name.lower() in text
        value_found = expected_value.lower() in text
        status_found = expected_status.lower() in text

        passed = test_found and value_found and status_found

        finding_results.append({
            "test": test_name,
            "expected_value": expected_value,
            "expected_status": expected_status,
            "passed": passed
        })

    normal_results = []

    for test_name in expected_normal:
        found = contains_case_insensitive(
            response,
            test_name
        )

        normal_results.append({
            "test": test_name,
            "mentioned": found
        })

    return finding_results, normal_results


def main():

    cases = load_cases()

    prompt_manager = PromptManager()
    gemini_client = GeminiClient()

    total_expected_findings = 0
    correctly_identified = 0

    total_time = 0

    print("=" * 70)
    print("MedSaarthi-AI Report Analysis Evaluation")
    print("=" * 70)

    for case in cases:

        print(f"\n{'-' * 70}")
        print(f"Test Case {case['id']}")
        print(f"{'-' * 70}")

        response, elapsed = analyze_report(
            case["report"],
            prompt_manager,
            gemini_client
        )

        total_time += elapsed

        findings, normals = evaluate_case(
            case,
            response
        )

        for result in findings:

            total_expected_findings += 1

            if result["passed"]:
                correctly_identified += 1

            status = "PASS" if result["passed"] else "FAIL"

            print(
                f"[{status}] "
                f"{result['test']} | "
                f"Expected: {result['expected_status']} "
                f"({result['expected_value']})"
            )

        print(f"Response time: {elapsed:.2f} seconds")

        print("\nAI Response:")
        print(response)

    if total_expected_findings > 0:
        finding_accuracy = (
            correctly_identified
            / total_expected_findings
        )
    else:
        finding_accuracy = 0

    average_time = total_time / len(cases)

    print("\n")
    print("=" * 70)
    print("FINAL RESULTS")
    print("=" * 70)

    print(f"Reports evaluated        : {len(cases)}")
    print(
        f"Expected abnormal findings: "
        f"{total_expected_findings}"
    )
    print(
        f"Correctly identified    : "
        f"{correctly_identified}"
    )
    print(
        f"Finding accuracy        : "
        f"{finding_accuracy:.2%}"
    )
    print(
        f"Average response time   : "
        f"{average_time:.2f} seconds"
    )

    print("=" * 70)


if __name__ == "__main__":
    main()