import json

from pathlib import Path
from statistics import mean

from llm_judge import evaluate_answer


# 1. Configure project paths
BASE_DIR = Path(__file__).resolve().parent

DATASET_PATH = (
    BASE_DIR / "datasets" / "hallucination_dataset.json"
)

RESULT_PATH = (
    BASE_DIR / "results" / "hallucination_evaluation.json"
)


# 2. Load evaluation cases
def load_dataset():

    with DATASET_PATH.open(
        "r",
        encoding="utf-8",
    ) as file:

        return json.load(file)


# 3. Calculate classification metrics
def calculate_metrics(results):

    tp = fp = tn = fn = 0

    for result in results:

        expected = result["expected_hallucination"]

        predicted = result["hallucination_detected"]

        if expected and predicted:
            tp += 1

        elif not expected and predicted:
            fp += 1

        elif not expected and not predicted:
            tn += 1

        else:
            fn += 1

    total = tp + fp + tn + fn

    accuracy = (
        (tp + tn) / total
        if total
        else 0.0
    )

    precision = (
        tp / (tp + fp)
        if tp + fp
        else 0.0
    )

    recall = (
        tp / (tp + fn)
        if tp + fn
        else 0.0
    )

    f1 = (
        2 * precision * recall
        / (precision + recall)
        if precision + recall
        else 0.0
    )

    return {
        "true_positive": tp,
        "false_positive": fp,
        "true_negative": tn,
        "false_negative": fn,
        "accuracy": accuracy,
        "precision": precision,
        "recall": recall,
        "f1_score": f1,
    }


# 4. Run evaluation
def main():

    dataset = load_dataset()

    if not dataset:
        raise ValueError("The dataset is empty.")

    results = []

    for test_case in dataset:

        evaluation = evaluate_answer(
            question=test_case["question"],
            context=test_case["context"],
            reference_answer=test_case["reference_answer"],
            generated_answer=test_case["generated_answer"],
        )

        result = {
            "id": test_case["id"],
            "expected_hallucination": (
                test_case["expected_hallucination"]
            ),
            **evaluation.model_dump(),
        }

        result["passed"] = (
            result["expected_hallucination"]
            == result["hallucination_detected"]
        )

        results.append(result)

        status = "PASS" if result["passed"] else "FAIL"

        print(
            f"[{status}] {result['id']} | "
            f"Faithfulness: {result['faithfulness']}/5 | "
            f"Relevance: {result['relevance']}/5 | "
            f"Correctness: {result['correctness']}/5 | "
            f"Hallucination: "
            f"{result['hallucination_detected']}"
        )


    # 5. Calculate summary metrics
    metrics = calculate_metrics(results)

    summary = {
        **metrics,
        "mean_faithfulness": mean(
            item["faithfulness"]
            for item in results
        ),
        "mean_relevance": mean(
            item["relevance"]
            for item in results
        ),
        "mean_correctness": mean(
            item["correctness"]
            for item in results
        ),
    }

    print("\n--- Judge Evaluation Summary ---")

    for name, value in summary.items():

        print(f"{name}: {value:.4f}")


    # 6. Save evaluation results
    RESULT_PATH.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    with RESULT_PATH.open(
        "w",
        encoding="utf-8",
    ) as file:

        json.dump(
            {
                "summary": summary,
                "results": results,
            },
            file,
            indent=4,
        )

    print(f"\nResults saved to: {RESULT_PATH}")


if __name__ == "__main__":

    main()