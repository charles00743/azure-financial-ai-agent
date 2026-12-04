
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


# 2. Generate embeddings in a single request
def get_embeddings(texts: list[str]) -> list[list[float]]:

    response = client.embeddings.create(
        model=os.environ["AZURE_OPENAI_EMBEDDING_DEPLOYMENT"],
        input=texts
    )

    return [item.embedding for item in response.data]


# 3. Calculate cosine similarity
def cosine_similarity(u: list[float], v: list[float]) -> float:

    dot_product = sum(a * b for a, b in zip(u, v))

    norm_u = math.sqrt(sum(a ** 2 for a in u))
    norm_v = math.sqrt(sum(b ** 2 for b in v))

    return dot_product / (norm_u * norm_v)


# 4. Define sample texts
texts = [
    "Value at Risk",
    "Expected Shortfall",
    "Market risk measurement",
    "Black-Scholes option pricing",
    "Playing football",
    "Value at Risk"
]

# 5. Generate embeddings
embeddings = get_embeddings(texts)

# 6. Select reference vector
reference = embeddings[0]

print("Reference text:", texts[0])
print("\n--- Cosine Similarity ---")

# 7. Compare embeddings
for text, embedding in zip(texts, embeddings):

    score = cosine_similarity(reference, embedding)

    print(f"{score:.6f} | {text}")
