
import os
from dotenv import load_dotenv
from openai import OpenAI

from azure.core.credentials import AzureKeyCredential
from azure.search.documents import SearchClient
from azure.search.documents.models import VectorizedQuery

load_dotenv()

# 1. Initialize Azure OpenAI client
openai_client = OpenAI(
    api_key=os.environ["AZURE_OPENAI_API_KEY"],
    base_url=os.environ["AZURE_OPENAI_ENDPOINT"]
)

EMBEDDING_MODEL = os.environ[
    "AZURE_OPENAI_EMBEDDING_DEPLOYMENT"
]

# 2. Initialize Azure AI Search client
search_client = SearchClient(
    endpoint=os.environ["AZURE_SEARCH_ENDPOINT"],
    index_name=os.environ["AZURE_SEARCH_INDEX_NAME"],
    credential=AzureKeyCredential(
        os.environ["AZURE_SEARCH_API_KEY"]
    )
)

TOP_K = 5

SELECT_FIELDS = [
    "id",
    "content",
    "source",
    "page",
    "chunk_index"
]


# 3. Generate query embedding
def get_embedding(text):

    response = openai_client.embeddings.create(
        model=EMBEDDING_MODEL,
        input=text
    )

    return response.data[0].embedding


# 4. Keyword search
def keyword_search(query):

    results = search_client.search(
        search_text=query,
        select=SELECT_FIELDS,
        top=TOP_K
    )

    return list(results)


# 5. Vector search
def vector_search(query_vector):

    vector_query = VectorizedQuery(
        vector=query_vector,
        k_nearest_neighbors=TOP_K,
        fields="content_vector"
    )

    results = search_client.search(
        search_text=None,
        vector_queries=[vector_query],
        select=SELECT_FIELDS,
        top=TOP_K
    )

    return list(results)


# 6. Hybrid search
def hybrid_search(query, query_vector):

    vector_query = VectorizedQuery(
        vector=query_vector,
        k_nearest_neighbors=TOP_K,
        fields="content_vector"
    )

    results = search_client.search(
        search_text=query,
        vector_queries=[vector_query],
        select=SELECT_FIELDS,
        top=TOP_K
    )

    return list(results)


# 7. Display search results
def display_results(title, results):

    print(f"\n--- {title} ---")

    for rank, doc in enumerate(results, start=1):

        print(
            f"\nRank: {rank} | "
            f"Page: {doc['page']} | "
            f"Score: {doc['@search.score']:.6f}"
        )

        print("Source:", doc["source"])
        print("Content:", doc["content"][:250])


# 8. Search comparison loop
if __name__ == "__main__":

    print("Azure AI Search comparison is ready.")

    print(
        "Indexed documents:",
        search_client.get_document_count()
    )

    while True:

        question = input("\nSearch query: ").strip()

        if question.lower() == "exit":
            break

        if not question:
            continue

        # Generate the query vector only once
        query_vector = get_embedding(question)

        # Execute three search methods
        keyword_results = keyword_search(question)

        vector_results = vector_search(query_vector)

        hybrid_results = hybrid_search(
            question,
            query_vector
        )

        # Display results
        display_results(
            "Keyword Search (BM25)",
            keyword_results
        )

        display_results(
            "Vector Search (HNSW)",
            vector_results
        )

        display_results(
            "Hybrid Search (RRF)",
            hybrid_results
        )
