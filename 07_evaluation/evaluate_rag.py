import json
import sys
import time

from pathlib import Path
from statistics import mean

from azure.search.documents.models import VectorizedQuery

from rag_metrics import evaluate_retrieval


# 1. Configure project paths
BASE_DIR = Path(__file__).resolve().parent

PROJECT_ROOT = BASE_DIR.parent

sys.path.insert(
    0,
    str(PROJECT_ROOT / "03_rag"),
)


# 2. Reuse existing Azure Search components
from search_comparison import (
    search_client,
    get_embedding,
)


# 3. Configure evaluation
DATASET_PATH = (
    BASE_DIR / "datasets" / "rag_dataset.json"
)

RESULT_PATH = (
    BASE_DIR / "results" / "rag_evaluation.json"
)

TOP_K = 5

CANDIDATE_K = 20

SEARCH_METHODS = [
    "keyword",
    "vector",
    "hybrid",
]

SELECT_FIELDS = [
    "id",
    "content",
    "source",
    "page",
]


# 4. Load the evaluation dataset
def load_dataset():

    with DATASET_PATH.open(
        "r",
        encoding="utf-8",
    ) as file:

        return json.load(file)


# 5. Retrieve documents using Azure AI Search
def retrieve_documents(
    question,
    embedding,
    method,
):

    if method == "keyword":

        results = search_client.search(
            search_text=question,
            select=SELECT_FIELDS,
            top=CANDIDATE_K,
        )

    elif method == "vector":

        vector_query = VectorizedQuery(
            vector=embedding,
            k_nearest_neighbors=CANDIDATE_K,
            fields="content_vector",
        )

        results = search_client.search(
            search_text=None,
            vector_queries=[vector_query],
            select=SELECT_FIELDS,
            top=CANDIDATE_K,
        )

    elif method == "hybrid":

        vector_query = VectorizedQuery(
            vector=embedding,
            k_nearest_neighbors=CANDIDATE_K,
            fields="content_vector",
        )

        results = search_client.search(
            search_text=question,
            vector_queries=[vector_query],
            select=SELECT_FIELDS,
            top=CANDIDATE_K,
        )

    else:

        raise ValueError(
            f"Unknown search method: {method}"
        )

    return list(results)


# 6. Convert chunk results into unique PDF pages
def extract_unique_pages(documents):

    pages = []

    seen = set()

    for document in documents:

        page = document.get("page")

        if page is None:
            continue

        if page not in seen:

            pages.append(page)

            seen.add(page)

        if len(pages) >= TOP_K:

            break

    return pages


# 7. Evaluate a single question
def evaluate_question(test_case):

    question = test_case["question"]

    relevant_pages = test_case["expected_pages"]

    # Generate the query embedding only once
    embedding_start = time.perf_counter()

    embedding = get_embedding(question)

    embedding_latency = (
        time.perf_counter() - embedding_start
    )

    results = []

    for method in SEARCH_METHODS:

        start_time = time.perf_counter()

        documents = retrieve_documents(
            question,
            embedding,
            method,
        )

        retrieved_pages = extract_unique_pages(
            documents
        )

        latency = (
            time.perf_counter() - start_time
        )

        metrics = evaluate_retrieval(
            retrieved_pages,
            relevant_pages,
            k=TOP_K,
        )

        result = {
            "id": test_case["id"],
            "question": question,
            "method": method,
            "expected_pages": relevant_pages,
            "retrieved_pages": retrieved_pages,
            "search_latency_seconds": latency,
            "embedding_latency_seconds": (
                embedding_latency
                if method != "keyword"
                else 0.0
            ),
            "total_latency_seconds": (
                latency + embedding_latency
                if method != "keyword"
                else latency
            ),
            **metrics,
        }

        results.append(result)

        print(
            f"  {method:8s} | "
            f"Pages: {retrieved_pages} | "
            f"Recall: {metrics['recall']:.2f} | "
            f"RR: {metrics['reciprocal_rank']:.2f} | "
            f"NDCG: {metrics['ndcg']:.2f} | "
            f"Search latency: {latency:.3f}s"
        )

    return results


# 8. Aggregate evaluation results
def aggregate_results(results):

    summary = {}

    for method in SEARCH_METHODS:

        method_results = [
            result
            for result in results
            if result["method"] == method
        ]

        summary[method] = {
            "number_of_questions": len(
                method_results
            ),
            "mean_precision": mean(
                item["precision"]
                for item in method_results
            ),
            "mean_recall": mean(
                item["recall"]
                for item in method_results
            ),
            "mrr": mean(
                item["reciprocal_rank"]
                for item in method_results
            ),
            "mean_ndcg": mean(
                item["ndcg"]
                for item in method_results
            ),
            "mean_search_latency_seconds": mean(
                item["search_latency_seconds"]
                for item in method_results
            ),
            "mean_total_latency_seconds": mean(
                item["total_latency_seconds"]
                for item in method_results
            ),
        }

    return summary


# 9. Run the evaluation
def main():

    dataset = load_dataset()

    if not dataset:

        raise ValueError(
            "The evaluation dataset is empty."
        )

    all_results = []

    for test_case in dataset:

        print(
            f"\n[{test_case['id']}] "
            f"{test_case['question']}"
        )

        question_results = evaluate_question(
            test_case
        )

        all_results.extend(question_results)

    summary = aggregate_results(
        all_results
    )

    print("\n--- RAG Evaluation Summary ---")

    for method, metrics in summary.items():

        print(f"\nSearch method: {method}")

        for name, value in metrics.items():

            print(f"  {name}: {value:.4f}")

    output = {
        "top_k": TOP_K,
        "candidate_k": CANDIDATE_K,
        "summary": summary,
        "results": all_results,
    }

    RESULT_PATH.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    with RESULT_PATH.open(
        "w",
        encoding="utf-8",
    ) as file:

        json.dump(
            output,
            file,
            indent=4,
        )

    print(f"\nResults saved to: {RESULT_PATH}")


if __name__ == "__main__":

    main()