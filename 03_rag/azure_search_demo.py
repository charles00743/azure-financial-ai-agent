
import os
from dotenv import load_dotenv
from azure.core.credentials import AzureKeyCredential
from azure.search.documents.indexes import SearchIndexClient

load_dotenv()

# 1. Load Azure AI Search configuration
endpoint = os.environ["AZURE_SEARCH_ENDPOINT"]

api_key = os.environ["AZURE_SEARCH_API_KEY"]

# 2. Create search credentials
credential = AzureKeyCredential(api_key)

# 3. Initialize the index management client
index_client = SearchIndexClient(
    endpoint=endpoint,
    credential=credential
)

# 4. Retrieve existing indexes
indexes = list(index_client.list_index_names())

# 5. Display connection information
print("Azure AI Search connection successful.")

print("Endpoint:", endpoint)

print("Number of indexes:", len(indexes))

print("Existing indexes:", indexes)
