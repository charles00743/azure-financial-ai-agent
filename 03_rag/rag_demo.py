
import os
import re
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

# 1. Initialize Azure OpenAI client
client = OpenAI(
    api_key=os.environ["AZURE_OPENAI_API_KEY"],
    base_url=os.environ["AZURE_OPENAI_ENDPOINT"]
)

# 2. Create a sample knowledge base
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
    }
]


# 3. Define a simple retrieval function
def retrieve(query, top_k=1):

    query_words = set(re.findall(r"\w+", query.lower()))

    scored_documents = []

    for document in documents:

        document_words = set(
            re.findall(r"\w+", document["text"].lower())
        )

        score = len(query_words & document_words)

        scored_documents.append((score, document))

    scored_documents.sort(
        key=lambda x: x[0],
        reverse=True
    )

    return [
        document
        for score, document in scored_documents[:top_k]
        if score > 0
    ]


# 4. Get user question
question = input("User: ")

# 5. Retrieve relevant documents
results = retrieve(question)

print("\n--- Retrieved Documents ---")

for document in results:
    print(document)

# 6. Build context
context = "\n".join(
    f"[{doc['id']}] {doc['text']}"
    for doc in results
)

# 7. Build augmented prompt
prompt = f"""
Context:
{context}

Question:
{question}
"""

# 8. Generate answer
response = client.responses.create(
    model=os.environ["AZURE_OPENAI_DEPLOYMENT"],
    instructions=(
        "You are a financial risk analyst. "
        "Answer using only the provided context. "
        "Cite the document ID. "
        "If the information is unavailable, say so."
    ),
    input=prompt
)

# 9. Print final answer
print("\nAgent:", response.output_text)

print("\n--- Token Usage ---")
print(response.usage.total_tokens)
