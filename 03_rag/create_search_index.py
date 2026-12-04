
import os
from dotenv import load_dotenv
from azure.core.credentials import AzureKeyCredential

from azure.search.documents.indexes import SearchIndexClient

from azure.search.documents.indexes.models import (
    SearchIndex,
    SimpleField,
    SearchableField,
    SearchField,
    SearchFieldDataType,
    VectorSearch,
    VectorSearchProfile,
    HnswAlgorithmConfiguration,
    HnswParameters
)

load_dotenv()

# 1. Initialize the index management client
index_client = SearchIndexClient(
    endpoint=os.environ["AZURE_SEARCH_ENDPOINT"],
    credential=AzureKeyCredential(
        os.environ["AZURE_SEARCH_API_KEY"]
    )
)

INDEX_NAME = os.environ["AZURE_SEARCH_INDEX_NAME"]

# 2. Define index fields
fields = [
    SimpleField(
        name="id",
        type=SearchFieldDataType.String,
        key=True,
        filterable=True
    ),

    SearchableField(
        name="content",
        type=SearchFieldDataType.String
    ),

    SimpleField(
        name="source",
        type=SearchFieldDataType.String,
        filterable=True,
        facetable=True
    ),

    SimpleField(
        name="page",
        type=SearchFieldDataType.Int32,
        filterable=True,
        sortable=True
    ),

    SimpleField(
        name="chunk_index",
        type=SearchFieldDataType.Int32,
        filterable=True
    ),

    SearchField(
        name="content_vector",
        type=SearchFieldDataType.Collection(
            SearchFieldDataType.Single
        ),
        searchable=True,
        vector_search_dimensions=1536,
        vector_search_profile_name="vector-profile"
    )
]

# 3. Configure HNSW vector search
vector_search = VectorSearch(
    algorithms=[
        HnswAlgorithmConfiguration(
            name="hnsw-config",
            parameters=HnswParameters(
                metric="cosine",
                m=4,
                ef_construction=400,
                ef_search=500
            )
        )
    ],
    profiles=[
        VectorSearchProfile(
            name="vector-profile",
            algorithm_configuration_name="hnsw-config"
        )
    ]
)

# 4. Define the search index
index = SearchIndex(
    name=INDEX_NAME,
    fields=fields,
    vector_search=vector_search
)

# 5. Create or update the index
result = index_client.create_or_update_index(index)

print("Index created successfully.")
print("Index name:", result.name)

# 6. Display index fields
print("\n--- Index Schema ---")

for field in result.fields:
    print(f"{field.name}: {field.type}")
