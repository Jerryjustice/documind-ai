
import chromadb
from pathlib import Path


# Define where ChromaDB stores its data
VECTOR_DB_PATH = Path("vector_db")

VECTOR_DB_PATH.mkdir(exist_ok=True)


# Initialize the persistent ChromaDB client
client = chromadb.PersistentClient(
    path=str(VECTOR_DB_PATH)
)


# Create or connect to the document collection
collection = client.get_or_create_collection(
    name="documents"
)


def store_embeddings(
    document_id: str,
    chunks: list[str],
    embeddings,
    filename: str,
    saved_filename: str = ""
):
    """
    Store document chunks, embeddings, and metadata.
    """

    if not chunks:
        return 0

    ids = [
        f"{document_id}_{index}"
        for index in range(len(chunks))
    ]

    metadata = [
        {
            "document_id": document_id,
            "filename": filename,
            "saved_filename": saved_filename,
            "chunk_index": index
        }
        for index in range(len(chunks))
    ]

    collection.add(
        ids=ids,
        documents=chunks,
        embeddings=embeddings.tolist(),
        metadatas=metadata
    )

    return len(chunks)


def search_similar_chunks(
    query_embedding,
    n_results: int = 3
):
    """
    Search for relevant and unique document chunks.
    """

    total_records = collection.count()

    if total_records == 0:
        return []

    candidate_count = min(n_results * 5, total_records)

    results = collection.query(
        query_embeddings=[query_embedding.tolist()],
        n_results=candidate_count,
        include=["documents", "metadatas", "distances"]
    )

    matches = []
    seen_text = set()

    for index, text in enumerate(results["documents"][0]):

        normalized_text = " ".join(text.split()).casefold()

        if not normalized_text or normalized_text in seen_text:
            continue

        seen_text.add(normalized_text)

        matches.append({
            "id": results["ids"][0][index],
            "text": text,
            "metadata": results["metadatas"][0][index],
            "distance": results["distances"][0][index]
        })

        if len(matches) >= n_results:
            break

    return matches


def list_documents():
    """
    Retrieve all unique uploaded documents.
    """

    results = collection.get(
        include=["metadatas"]
    )

    documents = {}

    for metadata in results["metadatas"]:
        document_id = metadata["document_id"]

        if document_id not in documents:
            documents[document_id] = {
                "document_id": document_id,
                "filename": metadata["filename"],
                "saved_filename": metadata.get("saved_filename", ""),
                "chunk_count": 0
            }

        documents[document_id]["chunk_count"] += 1

    return list(documents.values())


def delete_document(document_id: str):
    """
    Delete all stored chunks and embeddings for a document.
    """

    results = collection.get(
        where={"document_id": document_id},
        include=[]
    )

    ids = results["ids"]

    if not ids:
        return 0

    collection.delete(ids=ids)

    return len(ids)
