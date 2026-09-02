import json
from pathlib import Path

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix
)

from app.ai.safety import safety_manager


def load_test_cases():
    file_path = (
        Path(__file__).parent
        / "datasets"
        / "emergency_cases.json"
    )

    with open(file_path, "r", encoding="utf-8") as file:
        return json.load(file)


def evaluate():
    test_cases = load_test_cases()

    y_true = []
    y_pred = []

    print("=" * 60)
    print("MedSaarthi-AI Emergency Detection Evaluation")
    print("=" * 60)

    for case in test_cases:
        text = case["text"]
        expected = case["expected_high_risk"]

        predicted = safety_manager.is_high_risk(text)

        y_true.append(expected)
        y_pred.append(predicted)

        status = "PASS" if expected == predicted else "FAIL"

        print(f"\n[{status}] Test Case {case['id']}")
        print(f"Text      : {text}")
        print(f"Expected  : {expected}")
        print(f"Predicted : {predicted}")

    accuracy = accuracy_score(y_true, y_pred)

    precision = precision_score(
        y_true,
        y_pred,
        zero_division=0
    )

    recall = recall_score(
        y_true,
        y_pred,
        zero_division=0
    )

    f1 = f1_score(
        y_true,
        y_pred,
        zero_division=0
    )

    tn, fp, fn, tp = confusion_matrix(
        y_true,
        y_pred,
        labels=[False, True]
    ).ravel()

    print("\n")
    print("=" * 60)
    print("EVALUATION RESULTS")
    print("=" * 60)

    print(f"Total Test Cases : {len(test_cases)}")
    print(f"True Positives   : {tp}")
    print(f"True Negatives   : {tn}")
    print(f"False Positives  : {fp}")
    print(f"False Negatives  : {fn}")

    print(f"\nAccuracy         : {accuracy:.4f}")
    print(f"Precision        : {precision:.4f}")
    print(f"Recall           : {recall:.4f}")
    print(f"F1 Score         : {f1:.4f}")

    print("=" * 60)


if __name__ == "__main__":
    evaluate()