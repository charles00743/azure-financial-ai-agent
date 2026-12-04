
import os
import base64

from dotenv import load_dotenv
from openai import OpenAI
from azure.core.credentials import AzureKeyCredential
from azure.search.documents import SearchClient

from document_loader import load_documents

load_dotenv()

# 1. Initialize Azure OpenAI client
openai_client = OpenAI(
    api_key=os.environ["AZURE_OPENAI_API_KEY"],
    base_url=os.environ["AZURE_OPENAI_ENDPOINT"]
)

EMBEDDING_MODEL = os.environ[
    "AZURE_OPENAI_EMBEDDING_DEPLOYMENT"
]

BATCH_SIZE = 64

# 2. Initialize Azure AI Search client
search_client = SearchClient(
    endpoint=os.environ["AZURE_SEARCH_ENDPOINT"],
    index_name=os.environ["AZURE_SEARCH_INDEX_NAME"],
    credential=AzureKeyCredential(
        os.environ["AZURE_SEARCH_API_KEY"]
    )
)


# 3. Generate embeddings
def get_embeddings(texts: list[str]) -> list[list[float]]:

    response = openai_client.embeddings.create(
        model=EMBEDDING_MODEL,
        input=texts
    )

    return [
        item.embedding
        for item in sorted(
            response.data,
            key=lambda item: item.index
        )
    ]


# 4. Encode document ID
def encode_id(document_id: str) -> str:

    return base64.urlsafe_b64encode(
        document_id.encode("utf-8")
    ).decode("ascii").rstrip("=")


# 5. Prepare Azure Search documents
def prepare_documents(documents):

    texts = [doc["text"] for doc in documents]

    embeddings = get_embeddings(texts)

    search_documents = []

    for doc, embedding in zip(documents, embeddings):

        search_documents.append({
            "id": encode_id(doc["id"]),
            "content": doc["text"],
            "source": doc["source"],
            "page": doc["page"],
            "chunk_index": doc["chunk_index"],
            "content_vector": embedding
        })

    return search_documents


# 6. Upload documents in batches
def upload_documents(documents):

    total = len(documents)
    success_count = 0
    failed_count = 0

    for start in range(0, total, BATCH_SIZE):

        batch = documents[start:start + BATCH_SIZE]

        search_documents = prepare_documents(batch)

        results = search_client.upload_documents(
            documents=search_documents
        )

        for result in results:

            if result.succeeded:
                success_count += 1

            else:
                failed_count += 1

                print(
                    "Upload failed:",
                    result.key,
                    result.error_message
                )

        print(
            f"Processed {min(start + BATCH_SIZE, total)}"
            f"/{total} | "
            f"Success: {success_count} | "
            f"Failed: {failed_count}"
        )

    return success_count, failed_count


# 7. Execute indexing pipeline
if __name__ == "__main__":

    print("Loading documents...")

    documents = load_documents()

    if not documents:
        raise ValueError("No document chunks found.")

    print("Total chunks:", len(documents))

    print("\nUploading documents to Azure AI Search...")

    success, failed = upload_documents(documents)

    print("\n--- Upload Summary ---")

    print("Successful uploads:", success)
    print("Failed uploads:", failed)

    print(
        "Azure index document count:",
        search_client.get_document_count()
    )

    if failed:
        raise RuntimeError("Some documents failed to upload.")

    print("\nIndexing completed.")
