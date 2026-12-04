
import os
from pathlib import Path
from dotenv import load_dotenv

from azure.storage.blob import (
    BlobServiceClient,
    ContentSettings
)

load_dotenv()

# 1. Load storage configuration
CONNECTION_STRING = os.environ[
    "AZURE_STORAGE_CONNECTION_STRING"
]

CONTAINER_NAME = os.environ[
    "AZURE_STORAGE_CONTAINER"
]

DATA_DIR = Path(__file__).resolve().parent / "data"

# 2. Initialize Blob Storage client
blob_service_client = (
    BlobServiceClient.from_connection_string(
        CONNECTION_STRING
    )
)

# 3. Initialize container client
container_client = (
    blob_service_client.get_container_client(
        CONTAINER_NAME
    )
)


# 4. Upload a PDF file
def upload_pdf(file_path: Path):

    blob_client = container_client.get_blob_client(
        file_path.name
    )

    with open(file_path, "rb") as file:

        blob_client.upload_blob(
            file,
            overwrite=True,
            content_settings=ContentSettings(
                content_type="application/pdf"
            )
        )

    print("Uploaded:", file_path.name)

    return blob_client.url


# 5. List stored documents
def list_documents():

    blobs = container_client.list_blobs()

    for blob in blobs:

        print(
            f"Name: {blob.name} | "
            f"Size: {blob.size:,} bytes"
        )


# 6. Download a PDF file
def download_pdf(blob_name: str, output_path: Path):

    blob_client = container_client.get_blob_client(
        blob_name
    )

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with open(output_path, "wb") as file:

        downloader = blob_client.download_blob()

        downloader.readinto(file)

    print("Downloaded:", output_path)


# 7. Test Blob Storage operations
if __name__ == "__main__":

    print("Azure Blob Storage connection ready.")

    file_path = DATA_DIR / "basel_market_risk.pdf"

    if not file_path.exists():
        raise FileNotFoundError(file_path)

    print("\n--- Upload Document ---")

    blob_url = upload_pdf(file_path)

    print("Blob URL:", blob_url)

    print("\n--- Stored Documents ---")

    list_documents()

    print("\n--- Download Test ---")

    download_pdf(
        "basel_market_risk.pdf",
        DATA_DIR / "downloaded_basel_market_risk.pdf"
    )

    print("\nBlob Storage test completed.")
