
from sentence_transformers import SentenceTransformer


# Load the embedding model
model = SentenceTransformer("all-MiniLM-L6-v2")


def generate_embeddings(text_chunks: list[str]):
    """
    Convert a list of text chunks into numerical vectors.
    """

    if not text_chunks:
        return []

    embeddings = model.encode(text_chunks)

    return embeddings
