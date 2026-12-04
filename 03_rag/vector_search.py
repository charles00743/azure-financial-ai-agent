
import os
import math
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

# 1. Initialize Azure OpenAI client
client = OpenAI(
    api_key=os.environ["AZURE_OPENAI_API_KEY"],
    base_url=os.environ["AZURE_OPENAI_ENDPOINT"]
)


# 2. Define embedding function
def get_embeddings(texts: list[str]) -> list[list[float]]:

    response = client.embeddings.create(
        model=os.environ["AZURE_OPENAI_EMBEDDING_DEPLOYMENT"],
        input=texts
    )

    return [item.embedding for item in response.data]


# 3. Define cosine similarity
def cosine_similarity(u, v):

    dot_product = sum(a * b for a, b in zip(u, v))

    norm_u = math.sqrt(sum(a ** 2 for a in u))
    norm_v = math.sqrt(sum(b ** 2 for b in v))

    return dot_product / (norm_u * norm_v)


# 4. Create knowledge base
documents = [
    {
        "id": "DOC001",
        "text": "The internal daily VaR limit is 5 million euros."
    },
    {
        "id": "DOC002",
        "text": "The internal Expected Shortfall limit is 8 million euros."
    },
    {
        "id": "DOC003",
        "text": "Risk reports must be submitted every Monday."
    },
    {
        "id": "DOC004",
        "text": "The minimum liquidity buffer is 100 million euros."
    },
    {
        "id": "DOC005",
        "text": "European options are priced using the Black-Scholes model."
    }
]

# 5. Index documents
print("Indexing documents...")

texts = [doc["text"] for doc in documents]

embeddings = get_embeddings(texts)

for document, embedding in zip(documents, embeddings):
    document["embedding"] = embedding

print("Indexing completed.")


# 6. Define vector search
def vector_search(query: str, top_k: int = 2):

    query_embedding = get_embeddings([query])[0]

    results = []

    for document in documents:

        score = cosine_similarity(
            query_embedding,
            document["embedding"]
        )

        results.append({
            "id": document["id"],
            "text": document["text"],
            "score": score
        })

    results.sort(
        key=lambda x: x["score"],
        reverse=True
    )

    return results[:top_k]


# 7. Search loop
while True:

    question = input("\nSearch query: ").strip()

    if question.lower() == "exit":
        break

    if not question:
        continue

    results = vector_search(question)

    print("\n--- Search Results ---")

    for result in results:

        print(
            f"[{result['id']}] "
            f"Score: {result['score']:.6f}"
        )

        print(result["text"])
