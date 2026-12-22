
from app.services.text_splitter import split_text


def test_text_is_split_into_chunks():
    text = "A" * 2500

    chunks = split_text(text)

    assert len(chunks) == 3


def test_chunks_have_correct_size():
    text = "A" * 2500

    chunks = split_text(text)

    assert len(chunks[0]) == 1000
    assert len(chunks[1]) == 1000
    assert len(chunks[2]) == 800


def test_chunks_have_overlap():
    text = "A" * 2500

    chunks = split_text(text)

    assert chunks[0][-150:] == chunks[1][:150]


def test_empty_text_returns_empty_list():
    result = split_text("")

    assert result == []
