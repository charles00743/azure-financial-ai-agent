import json
from pathlib import Path
from statistics import mean


# 1. Define project paths
BASE_DIR = Path(__file__).resolve().parent

DATASET_PATH = BASE_DIR / "datasets" / "golden_dataset.json"

BASELINE_PATH = BASE_DIR / "datasets" / "baseline_results.json"

RESULT_PATH = BASE_DIR / "results" / "baseline_evaluation.json"


# 2. Load JSON data
def load_json(path: Path):

    with path.open("r", encoding="utf-8") as file:
        return json.load(file)


# 3. Evaluate an individual numerical answer
def evaluate_answer(test_case: dict, actual_answer: float):

    expected = test_case["expected_answer"]

    tolerance = test_case["tolerance"]

    absolute_error = abs(actual_answer - expected)

    relative_error = (
        absolute_error / abs(expected)
        if expected != 0
        else None
    )

    passed = absolute_error <= tolerance

    return {
        "id": test_case["id"],
        "category": test_case["category"],
        "expected_answer": expected,
        "actual_answer": actual_answer,
        "absolute_error": round(absolute_error, 6),
        "relative_error": relative_error,
        "tolerance": tolerance,
        "passed": passed,
    }


# 4. Run the evaluation
def main():

    dataset = load_json(DATASET_PATH)

    baseline = load_json(BASELINE_PATH)

    baseline_registry = {
        item["id"]: item["actual_answer"]
        for item in baseline
    }

    results = []

    for test_case in dataset:

        test_id = test_case["id"]

        if test_id not in baseline_registry:
            raise ValueError(f"Missing answer: {test_id}")

        actual_answer = baseline_registry[test_id]

        result = evaluate_answer(
            test_case,
            actual_answer,
        )

        results.append(result)

        status = "PASS" if result["passed"] else "FAIL"

        print(
            f"[{status}] {test_id} | "
            f"Expected: {result['expected_answer']} | "
            f"Actual: {result['actual_answer']} | "
            f"Error: {result['absolute_error']}"
        )


    # 5. Calculate evaluation metrics
    total_tests = len(results)

    passed_tests = sum(
        result["passed"]
        for result in results
    )

    accuracy = passed_tests / total_tests

    relative_errors = [
        result["relative_error"]
        for result in results
        if result["relative_error"] is not None
    ]

    mean_relative_error = (
        mean(relative_errors)
        if relative_errors
        else None
    )

    summary = {
        "total_tests": total_tests,
        "passed_tests": passed_tests,
        "failed_tests": total_tests - passed_tests,
        "accuracy": accuracy,
        "mean_relative_error": mean_relative_error,
        "results": results,
    }


    # 6. Display the evaluation summary
    print("\n--- Evaluation Summary ---")

    print(f"Total tests: {total_tests}")

    print(f"Passed tests: {passed_tests}")

    print(f"Failed tests: {total_tests - passed_tests}")

    print(f"Accuracy: {accuracy:.2%}")

    if mean_relative_error is not None:
        print(
            f"Mean relative error: "
            f"{mean_relative_error:.4%}"
        )


    # 7. Save the evaluation results
    RESULT_PATH.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    with RESULT_PATH.open("w", encoding="utf-8") as file:

        json.dump(
            summary,
            file,
            indent=4,
        )

    print(f"\nResults saved to: {RESULT_PATH}")


if __name__ == "__main__":
    main()