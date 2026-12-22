
from app.services.embedding_service import generate_embeddings


def test_embedding_generation():
    texts = [
        "Radio Access Network connects mobile devices.",
        "The 5G core manages mobile network services."
    ]

    embeddings = generate_embeddings(texts)

    assert embeddings.shape == (2, 384)


def test_empty_text_list():
    embeddings = generate_embeddings([])

    assert embeddings == []
