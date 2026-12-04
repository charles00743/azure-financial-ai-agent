
import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

# 1. Initialize Azure OpenAI client
client = OpenAI(
    api_key=os.environ["AZURE_OPENAI_API_KEY"],
    base_url=os.environ["AZURE_OPENAI_ENDPOINT"]
)


# 2. Define embedding function
def get_embedding(text: str) -> list[float]:

    response = client.embeddings.create(
        model=os.environ["AZURE_OPENAI_EMBEDDING_DEPLOYMENT"],
        input=text
    )

    return response.data[0].embedding


# 3. Get user input
text = input("Enter text: ")

# 4. Generate embedding
embedding = get_embedding(text)

# 5. Display embedding information
print("\n--- Embedding Information ---")

print("Text:", text)
print("Type:", type(embedding))
print("Dimensions:", len(embedding))

print("\nFirst 10 values:")
print(embedding[:10])

print("\nLast 10 values:")
print(embedding[-10:])

# 6. Calculate vector norm
norm = sum(x ** 2 for x in embedding) ** 0.5

print("\nL2 Norm:", norm)
