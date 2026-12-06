import math


# 1. Calculate Precision@K
def precision_at_k(retrieved, relevant, k):

    if k <= 0:
        raise ValueError("K must be positive.")

    top_k = retrieved[:k]

    hits = len(set(top_k) & set(relevant))

    return hits / k


# 2. Calculate Recall@K
def recall_at_k(retrieved, relevant, k):

    if k <= 0:
        raise ValueError("K must be positive.")

    relevant_set = set(relevant)

    if not relevant_set:
        return 0.0

    top_k = retrieved[:k]

    hits = len(set(top_k) & relevant_set)

    return hits / len(relevant_set)


# 3. Calculate Reciprocal Rank@K
def reciprocal_rank(retrieved, relevant, k):

    relevant_set = set(relevant)

    for rank, document in enumerate(
        retrieved[:k],
        start=1,
    ):

        if document in relevant_set:

            return 1.0 / rank

    return 0.0


# 4. Calculate NDCG@K
def ndcg_at_k(retrieved, relevant, k):

    relevant_set = set(relevant)

    seen = set()

    dcg = 0.0

    for rank, document in enumerate(
        retrieved[:k],
        start=1,
    ):

        if (
            document in relevant_set
            and document not in seen
        ):

            dcg += 1.0 / math.log2(rank + 1)

            seen.add(document)

    ideal_hits = min(
        len(relevant_set),
        k,
    )

    idcg = sum(
        1.0 / math.log2(rank + 1)
        for rank in range(1, ideal_hits + 1)
    )

    if idcg == 0:

        return 0.0

    return dcg / idcg


# 5. Calculate all metrics
def evaluate_retrieval(retrieved, relevant, k=5):

    if k <= 0:
        raise ValueError("K must be positive.")

    return {
        "precision": precision_at_k(
            retrieved, relevant, k
        ),
        "recall": recall_at_k(
            retrieved, relevant, k
        ),
        "reciprocal_rank": reciprocal_rank(
            retrieved, relevant, k
        ),
        "ndcg": ndcg_at_k(
            retrieved, relevant, k
        ),
    }


# 6. Run a simple demonstration
if __name__ == "__main__":

    retrieved = ["D", "A", "E", "B", "F"]

    relevant = ["A", "B", "C"]

    metrics = evaluate_retrieval(
        retrieved,
        relevant,
        k=5,
    )

    for name, value in metrics.items():

        print(f"{name}: {value:.4f}")