
import re
from pathlib import Path
from pypdf import PdfReader


# 1. Define document directory
DATA_DIR = Path(__file__).resolve().parent / "data"


# 2. Clean extracted text
def clean_text(text: str) -> str:

    text = re.sub(r"\s+", " ", text)

    return text.strip()


# 3. Load PDF documents
def load_pdf(file_path):

    reader = PdfReader(file_path)

    pages = []

    for page_number, page in enumerate(reader.pages, start=1):

        text = page.extract_text() or ""

        text = clean_text(text)

        if text:
            pages.append({
                "text": text,
                "source": file_path.name,
                "page": page_number
            })

    return pages


# 4. Split text into overlapping chunks
def split_text(
    text: str,
    chunk_size: int = 1000,
    chunk_overlap: int = 200
):

    if not 0 <= chunk_overlap < chunk_size:
        raise ValueError("Invalid chunk size or overlap.")

    chunks = []

    start = 0

    while start < len(text):

        end = min(start + chunk_size, len(text))

        chunk = text[start:end]

        chunks.append(chunk)

        if end == len(text):
            break

        start = end - chunk_overlap

    return chunks


# 5. Create chunks with metadata
def create_chunks(
    pages,
    chunk_size=1000,
    chunk_overlap=200
):

    documents = []

    for page in pages:

        chunks = split_text(
            page["text"],
            chunk_size,
            chunk_overlap
        )

        for index, chunk in enumerate(chunks, start=1):

            documents.append({
                "id": (
                    f"{page['source']}"
                    f"-p{page['page']}"
                    f"-c{index}"
                ),
                "text": chunk,
                "source": page["source"],
                "page": page["page"],
                "chunk_index": index
            })

    return documents


# 6. Load all PDF files
def load_documents():

    all_documents = []

    for file_path in sorted(DATA_DIR.glob("*.pdf")):

        print("Loading:", file_path.name)

        pages = load_pdf(file_path)

        documents = create_chunks(pages)

        all_documents.extend(documents)

    return all_documents


# 7. Test document processing
if __name__ == "__main__":

    documents = load_documents()

    print("\nTotal chunks:", len(documents))

    for document in documents[:3]:

        print("\n--- Document Chunk ---")

        print("ID:", document["id"])
        print("Source:", document["source"])
        print("Page:", document["page"])
        print("Chunk index:", document["chunk_index"])
        print("Characters:", len(document["text"]))
        print("Text:", document["text"])
